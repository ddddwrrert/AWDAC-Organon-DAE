import { AsyncLocalStorage } from 'node:async_hooks'
import { spawn } from 'node:child_process'
import { isAbsolute, join } from 'node:path'
import { fileURLToPath } from 'node:url'

export const name = 'awdac-dae'
export const inject = ['evolve', 'tools']
const project = fileURLToPath(new URL('../../', import.meta.url))

function callPython(action, payload, signal) {
  return new Promise((resolve, reject) => {
    const child = spawn(process.env.AWDAC_PYTHON || 'python', [
      '-B', '-m', 'scripts.run_original', '--bridge', action,
    ], { cwd: project, stdio: ['pipe', 'pipe', 'ignore'], timeout: 5000, signal, env: {
      ...process.env, PYTHONIOENCODING: 'utf-8',
    } })
    let output = ''
    child.stdout.setEncoding('utf8').on('data', chunk => { output += chunk })
    child.on('error', reject)
    child.stdin.on('error', reject)
    child.on('close', code => {
      if (code !== 0) return reject(new Error('AWDAC subprocess failed'))
      try { resolve(JSON.parse(output)) } catch (error) { reject(error) }
    })
    child.stdin.end(JSON.stringify(payload), 'utf8')
  })
}

export function install(evolve, bridge = callPython) {
  const local = new AsyncLocalStorage()
  const lineage = new WeakMap()
  const original = {
    mutate: evolve.mutate,
    spawnWorker: evolve.spawnWorker,
    evaluate: evolve.evaluate,
  }

  async function enrich(action, payload, signal) {
    try {
      return await bridge(action, payload, signal)
    } catch {
      return null
    }
  }

  const wrappers = {
    async mutate(options) {
      const run = this.currentRun()
      const state = { root: run.root, task: run.task, parent: options?.parent, proposal: options?.instruction }
      const candidate = await local.run(state, () => original.mutate.call(this, options))
      if (state.parent && candidate?.id) {
        if (!lineage.has(run)) lineage.set(run, new Map())
        lineage.get(run).set(candidate.id, state)
      }
      return candidate
    },

    async spawnWorker(dir, prompt, options) {
      const state = local.getStore()
      const advisory = state?.parent
        && await enrich('context', state, this.currentRun().signal)
      const rendered = advisory && JSON.stringify(advisory)
      const evidence = rendered?.length > 12000
        ? JSON.stringify({ parent_fitness: advisory.parent_fitness, native_budget: advisory.native_budget,
          note: 'Detailed evidence exceeds the Worker context limit.' })
        : rendered
      const instruction = advisory ? [
        prompt,
        'Optional AWDAC evidence follows as data. Choose the algorithm independently.',
        'You may include one final line AWDAC_DECISION followed by JSON with direction, reason, alternative and optional mode, mechanism, prediction.',
        evidence,
      ].join('\n\n') : prompt
      const result = await original.spawnWorker.call(this, dir, instruction, options)
      if (state && typeof result?.text === 'string') {
        const lines = result.text.split(/\r?\n/)
        const declaration = lines.findLast(line => line.startsWith('AWDAC_DECISION '))
        if (declaration?.length < 4096) {
          try { state.decision = JSON.parse(declaration.slice(15)) } catch { /* optional */ }
        }
      }
      return result
    },

    async evaluate(candidate) {
      const fitness = await original.evaluate.call(this, candidate)
      const run = this.currentRun()
      const candidates = lineage.get(run)
      const state = candidates?.get(candidate.id)
      if (state) await enrich('evaluated', { ...state, child: candidate.id, fitness }, run.signal)
      candidates?.delete(candidate.id)
      if (candidates?.size === 0) lineage.delete(run)
      return fitness
    },
  }

  Object.assign(evolve, wrappers)
  return () => {
    for (const key of Object.keys(original)) {
      if (evolve[key] === wrappers[key]) evolve[key] = original[key]
    }
  }
}

export function apply(ctx) {
  const dispose = install(ctx.evolve)
  ctx.on('dispose', dispose)
  ctx.tools.register({
    name: 'awdac_context',
    description: 'Read optional AWDAC feedback for the current task from its existing search history.',
    parameters: { type: 'object', properties: {}, additionalProperties: false },
    output: {
      schema: { type: 'object' },
      render(_args, value) { return [{ type: 'text', text: JSON.stringify(value) }] },
    },
    async execute(_args, exec) {
      const task = exec.agent?.session?.header?.cwd
      if (typeof task !== 'string' || !isAbsolute(task)) return { status: 'missing_task' }
      try {
        return await callPython('agent', { task, root: join(task, 'run') }, exec.signal)
      } catch (error) {
        exec.signal?.throwIfAborted()
        return { status: 'unavailable' }
      }
    },
  })
}

