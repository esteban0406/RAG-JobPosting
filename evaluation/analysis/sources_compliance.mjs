// Constraint compliance of the jobs each answer was generated from: for every answer of an eval:generate run
// whose query has an expected filter, the share of its first 5 sources that meets that filter (C@5 of the
// context, judge-free). Writes <run>/sources-compliance.csv; tables.py joins it with the run's RAGAS scores
// (A7 of the final round: do the context metrics see the A4 failure?). Replaces a4_context_metrics.mjs.
// Needs backend/dist (pnpm build) and a dump of the corpus' filterable fields:
//   docker exec <postgres container> psql -U postgres -d <corpus db> -At -c "SELECT json_agg(json_build_object('id',id,'jobType',\"jobType\",'isRemote',\"isRemote\",'minSalary',\"minSalary\",'maxSalary',\"maxSalary\")) FROM \"Job\"" > jobs.json
//   node evaluation/analysis/sources_compliance.mjs jobs.json [--filters-from <run>] <generate run dir>...
// --filters-from takes the expected filters from another run's queries.jsonl, for the queries whose text is the
// same in both: the Iteration 1 run predates the expected filters, so it borrows the final dataset's.
import { readFileSync, writeFileSync } from 'fs';
import { dirname, join, resolve } from 'path';
import { fileURLToPath } from 'url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const { matchesFilter } = await import(join(root, 'backend/dist/src/retrieval/job-filter.js'));
const args = process.argv.slice(2);
const at = args.indexOf('--filters-from');
const filtersFrom = at >= 0 ? args.splice(at, 2)[1] : null;
const [jobsFile, ...runs] = args;
if (!jobsFile || !runs.length) {
  console.error('usage: node sources_compliance.mjs jobs.json [--filters-from <run>] <generate run dir>...');
  process.exit(2);
}
const jobs = new Map(JSON.parse(readFileSync(jobsFile, 'utf8')).map((j) => [j.id, j]));
// Same rule as the CLI's loadDataset: "//" lines are comments.
const load = (f) => readFileSync(f, 'utf8').split('\n').filter((l) => l.trim() && !l.startsWith('//')).map((l) => JSON.parse(l));

for (const run of runs) {
  const queries = load(join(run, 'queries.jsonl'));
  const source = filtersFrom
    ? (() => {
        const text = new Map(queries.map((q) => [q.id, q.text]));
        return load(join(filtersFrom, 'queries.jsonl')).filter((q) => text.get(q.id) === q.text);
      })()
    : queries;
  const filters = new Map(source
    .filter((q) => q.expectedFilters && Object.keys(q.expectedFilters).length)
    .map((q) => [q.id, q.expectedFilters]));
  const lines = ['queryId,sources,compliant,c5'];
  for (const a of load(join(run, 'answers.jsonl'))) {
    const filter = filters.get(a.queryId);
    if (!filter || !a.sources?.length) continue;
    const top = a.sources.slice(0, 5);
    const compliant = top.filter((id) => jobs.has(id) && matchesFilter(jobs.get(id), filter)).length;
    lines.push(`${a.queryId},${top.length},${compliant},${compliant / top.length}`);
  }
  writeFileSync(join(run, 'sources-compliance.csv'), lines.join('\n') + '\n');
  console.log(`${run}: ${lines.length - 1} answers with an expected filter`);
}
