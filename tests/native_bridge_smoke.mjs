import assert from 'node:assert/strict'
import { spawn } from 'node:child_process'
import { cp, mkdir, mkdtemp, readFile, rm } from 'node:fs/promises'
import { join } from 'node:path'
import { Evolve } from '../Organon_original/plugins/dsh-evolve-loop/src/evolve.js'
import { apply } from '../awdac/integration/dsh_bridge.mjs'

const runtime = join(process.cwd(), 'runtime')
await mkdir(runtime, { recursive: true })
const task = await mkdtemp(join(runtime, 'native-smoke-'))
let workerCalls = 0
let evaluationCalls = 0
let workerPrompt
process.env.AWDAC_MEMORY = join(task, 'native.sqlite')
const evolve = new Evolve({
  subagents: {
    getProvider() { return true },
    async start(_, options) {
      workerCalls++
      workerPrompt = options.prompt[0].text
      return { result: Promise.resolve({ output: [{ type: 'text', text: 'AWDAC_DECISION {"direction":"Retain baseline for smoke comparison"}' }] }), dispose() {} }
    },
  },
  get(name) {
    if (name !== 'subprocess') return undefined
    return {
      async resolveExecutable() { return process.env.AWDAC_PYTHON || 'python' },
      spawn({ argv, cwd, env, signal }) {
        evaluationCalls++
        const child = spawn(argv[0], argv.slice(1), {
          cwd, env: { ...process.env, ...env }, signal, stdio: ['ignore', 'pipe', 'pipe'],
        })
        const buffers = { stdout: '', stderr: '' }
        for (const stream of Object.keys(buffers)) {
          child[stream].setEncoding('utf8').on('data', data => { buffers[stream] += data })
        }
        return {
          done: new Promise((resolve, reject) => {
            child.once('error', reject)
            child.once('close', (exitCode, signal) => resolve({ exitCode, signal }))
          }),
          collected: Object.fromEntries(Object.keys(buffers).map(stream =>
            [stream, { readFrom: () => ({ text: buffers[stream] }) }])),
        }
      },
    }
  },
})

try {
  await cp(new URL('../Organon_original/tasks/kernel_builder/', import.meta.url), task, { recursive: true })
  const stacks = evolve.providerStacks()
  let restore
  let tool
  apply({
    evolve,
    on(event, callback) { assert.equal(event, 'dispose'); restore = callback },
    tools: { register(definition) { tool = definition } },
  })
  const exec = { agent: { session: { header: { cwd: task } } } }
  const result = await evolve.run({ maxBudget: 100, candidates: 1 }, exec)
  const context = await tool.execute({}, exec)
  assert.equal(context.total_candidates, 2)
  assert.equal(context.experiments[0].id, 'c000001')
  assert.equal(context.experiments[0].native_evaluation.fitness_delta, 0)
  restore()
  assert.deepEqual(evolve.providerStacks(), stacks)
  assert.equal(result.remaining, 99)
  assert.equal(workerCalls, 1)
  assert.equal(evaluationCalls, 2)
  assert.match(workerPrompt, /Optional AWDAC evidence/)
  const resultFile = join(task, 'run', 'evals', 'c000001.json')
  const evaluated = JSON.parse(await readFile(resultFile, 'utf8'))
  assert.equal(evaluated.metrics.is_correct, true)
  console.log(JSON.stringify({ result, workerCalls, evaluationCalls, fitness: evaluated.fitness }))
} finally {
  // Only this uniquely named temporary copy may be removed.
  await rm(task, { recursive: true, force: true })
}
