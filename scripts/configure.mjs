import {readFileSync, writeFileSync} from 'node:fs'
const reference = readFileSync('.private/hw0.json','utf8').trim()
JSON.parse(reference)
const save = (path, value)=>writeFileSync(path,value,{mode:0o600})
save('.dev.vars','HW0_REFERENCE='+reference+'\n')
save('.private/secrets.json',JSON.stringify({HW0_REFERENCE:reference}))
const id = process.argv[2]
if (id) {
  if (!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(id)) {
    throw Error('请指定 D1 数据库 UUID')
  }
  const config = JSON.parse(readFileSync('wrangler.jsonc','utf8'))
  config.d1_databases[0].database_id = id
  save('wrangler.prod.local.json', JSON.stringify(config,null,2))
}
