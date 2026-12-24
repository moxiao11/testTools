<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { ArrowUpRight, BookOpen, ChevronRight, CircleCheck, Copy, Download, History, KeyRound, ListChecks, LogOut, RefreshCw, X } from 'lucide-vue-next'
import { assignments } from '../worker/cs61a'

const props=defineProps<{hw:string}>()
const id=props.hw
const hw=id.slice(-4)
const course=assignments[id]
const extra=!!course.extra && new URLSearchParams(location.search).get('track')==='extra'
const groups=extra ? course.extra! : course.course
const query='?hw='+id+(extra?'&track=extra':'')
const login='/api/github'+query+'&back=key'
const blog='https://moxiao11.github.io'
const guide=blog+'/courses/'+id+'/'
const zip=blog+'/assets/downloads/CS61A-'+hw+'.zip'
const suffix=extra?' --extra':''
document.title='CS 61A · '+hw.toUpperCase()+' · MoGrade'
type Data={
  active:boolean,label:string|null,version:string,
  scores:{problem:string,best:number,attempts:number}[],
  history:{problem:string,id:number,checks:string,created:number,passed:number,total:number}[]
}
const data=ref<Data>()
const busy=ref(false)
const error=ref('')
const dialog=ref<HTMLDialogElement>()
const selected=ref('')
const key=ref('')
const copied=ref(false)
const historyTab=ref(false)
const rows=computed(()=>Object.entries(groups).map(([q,g])=>{
  const s=data.value?.scores.find(v=>v.problem===q)
  return {...g,q,best:s?.best??0,attempts:s?.attempts??0,total:g.tests.length}
}))
const required=computed(()=>rows.value.filter(r=>!r.optional))
const passed=computed(()=>required.value.filter(r=>r.best===r.total).length)
const total=computed(()=>required.value.reduce((sum,r)=>sum+r.total,0))
const score=computed(()=>required.value.reduce((sum,r)=>sum+r.best,0))
const active=computed(()=>rows.value.find(r=>r.q===selected.value))
const last=computed(()=>data.value?.history.find(r=>r.problem===selected.value))
const testName=(name:string)=>name.split('::').at(-1)!.replace(/^hw\d+\./,'')
const time=(ts:number)=>new Date(ts*1000).toLocaleString('zh-CN',{month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit'})
async function request<T={key?:string}>(path:string,body?:object){
  const r=await fetch('/api/'+path,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{cache:'no-store'})
  const json=await r.json() as T & {error?:string}
  if(!r.ok)throw Error(json.error || '操作失败')
  return json
}
async function refresh(action?:'issue'|'revoke'|'logout'){
  if(busy.value)return
  if(action==='issue' && data.value?.active && !confirm('重新生成会停用原有的 CS 61A 密钥。继续吗？'))return
  if(action==='revoke' && !confirm('撤销后，所有使用此密钥的电脑都要重新登录。继续吗？'))return
  busy.value=true
  error.value=''
  try{
    if(action){
      key.value=''
      copied.value=false
      const res=action==='logout'?await request('logout',{}):await request('61a/key',{action})
      key.value=res.key||''
    }
    const latest=await request<Data>('61a/status'+query)
    if(data.value?.label!==latest.label)key.value=''
    data.value=latest
  }catch(e){error.value=e instanceof Error?e.message:'网络异常，请刷新'}
  finally{busy.value=false}
}
function open(q=''){
  selected.value=q
  copied.value=false
  dialog.value?.showModal()
}
async function copy(){
  try{await navigator.clipboard.writeText(key.value);copied.value=true}
  catch{error.value='请手动选中并复制密钥。'}
}
function focus(){if(!document.hidden)refresh()}
let timer:number
onMounted(async()=>{
  window.addEventListener('focus',focus)
  timer=window.setInterval(()=>{if(data.value?.label)focus()},20000)
  await refresh()
  if(location.hash==='#key')open()
  if(location.search.includes('error=oauth'))error.value='GitHub 授权未完成，请重试。'
  history.replaceState(null,'','/'+query)
})
onUnmounted(()=>{window.clearInterval(timer);window.removeEventListener('focus',focus)})
</script>

<template>
<header><nav>
  <a class="brand" href="/"><img src="/plane.svg" width="37" height="37" alt=""/>MoGrade</a>
  <div class="flex">
    <a class="source" href="/">CMU 10-414/714</a>
    <template v-if="data?.label">
      <span class="user">@{{data.label}}</span>
      <button class="icon" aria-label="退出" @click="refresh('logout')"><LogOut :size="16"/></button>
    </template>
    <a v-else class="btn" :href="login">GitHub 登录</a>
  </div>
</nav></header>
<main class="berkeley">
  <div class="course-nav">
    <div class="assignments" aria-label="切换作业">
      <a v-for="(_,k) in assignments" :key="k" :href="'/?hw='+k" :aria-current="k===id?'page':undefined">{{String(k).slice(-4).toUpperCase()}}</a>
    </div>
    <div class="tracks" v-if="course.extra">
      <a :href="'/?hw='+id" :aria-current="!extra?'true':undefined">原题</a>
      <a :href="'/?hw='+id+'&track=extra'" :aria-current="extra?'true':undefined">加测</a>
    </div>
  </div>
  <section class="hero">
    <div class="intro">
      <div class="eyebrow">UC BERKELEY <span>✦</span> CS 61A · FALL 2026</div>
      <h1>{{course.title}} <i>{{hw.toUpperCase()}}</i></h1>
      <p>{{extra?'MoGrade 加测 · 试一试容易遗漏的边界情况。':course.lang+' · 在本地写代码，按题提交自测结果。'}}</p>
      <div class="flex actions">
        <a class="primary" :href="guide"><BookOpen :size="16"/>中文题面</a>
        <a class="btn" :href="zip"><Download :size="16"/>作业包</a>
        <button class="btn" @click="open()"><KeyRound :size="16"/>{{data?.active?'管理密钥':'获取密钥'}}</button>
      </div>
    </div>
    <img class="student" src="/after-class.webp" alt="" width="1536" height="1024"/>
  </section>
  <aside>
    <strong>{{extra?'加测进度':'必做进度'}}</strong>
    <span class="big">{{passed}} <small>/ {{required.length}} 题</small></span>
    <div class="bars"><div v-for="r in required" :key="r.q"><div :style="{width:r.best/r.total*100+'%'}"></div></div></div>
    <span>已通过 <strong>{{score}} / {{total}}</strong> 个检查点</span>
  </aside>
  <p class="caption">在 {{hw}} 目录运行 <code>python3 mograde.py login</code>，再运行 <code>python3 mograde.py submit{{suffix}}</code>。{{extra?'加测独立计分。':'选做题和问卷不计入必做进度。'}}</p>
  <p v-if="error" class="note" role="alert">{{error}}</p>
  <div class="tabs">
    <button :class="{chosen:!historyTab}" @click="historyTab=false"><ListChecks :size="18"/>作业题目</button>
    <button :class="{chosen:historyTab}" @click="historyTab=true"><History :size="17"/>提交记录</button>
    <button class="refresh" :disabled="busy" @click="refresh()"><RefreshCw :size="14"/>刷新</button>
  </div>
  <section class="panel" v-if="!historyTab">
    <div class="grid labels"><span>题目</span><span>最佳成绩</span><span>状态</span><span></span></div>
    <button v-for="r in rows" :key="r.q" class="grid item" :class="{complete:r.best===r.total}" @click="open(r.q)">
      <span class="topic"><b>{{r.q.toUpperCase()}}</b><span>{{r.title}}{{r.optional?' · 选做':''}}<code>{{r.selectors.join(' · ')||'MoGrade 加测'}}</code></span></span>
      <span class="points">{{r.attempts?r.best:'–'}} <em>/ {{r.total}}</em></span>
      <span class="badge" :class="{done:r.best===r.total,partial:r.attempts&&r.best<r.total}">
        <CircleCheck v-if="r.best===r.total" :size="14"/>{{r.best===r.total?'已通过':r.attempts?'未通过':'未提交'}}
      </span><ChevronRight class="arrow" :size="17"/>
    </button>
  </section>
  <section class="panel" v-else>
    <p class="empty" v-if="!data?.history.length">提交后可以在这里回看每次测试的结果。</p>
    <div class="log" v-for="r in data?.history" :key="r.id">
      <span>{{groups[r.problem].title}}<code>{{time(r.created)}}</code></span>
      <div><div v-for="(ok,i) in JSON.parse(r.checks)" :key="i" :class="ok?'yes':'no'">{{ok?'✓':'×'}} {{testName(groups[r.problem].tests[Number(i)])}}</div></div>
      <span>{{r.passed}} / {{r.total}}</span>
    </div>
  </section>
  <footer>非官方自测 · 每题取单次最佳成绩 <a href="/">切换到 CMU 10-414/714</a></footer>
</main>
<dialog ref="dialog" @click.self="dialog?.close()" @close="key=''">
  <div class="inner">
    <button class="close icon" aria-label="关闭" @click="dialog?.close()"><X :size="20"/></button>
    <div class="eyebrow">CS 61A / {{hw.toUpperCase()}}</div>
    <template v-if="active">
      <h2>{{active.title}}</h2>
      <p>检查点 · {{last?'最近一次提交':'尚未提交'}}</p>
      <ul class="extra-cases"><li v-for="(name,i) in active.tests" :key="name">
        <span v-if="last" :class="JSON.parse(last.checks)[i]?'yes':'no'">{{JSON.parse(last.checks)[i]?'通过':'未过'}}</span>
        <b v-else>{{i+1}}</b> {{testName(name)}}
      </li></ul>
      <pre>python3 mograde.py test {{active.q}}{{suffix}}
python3 mograde.py submit {{active.q}}{{suffix}}</pre>
      <a class="btn" :href="guide">阅读中文题面 <ArrowUpRight :size="15"/></a>
    </template>
    <template v-else>
      <h2>连接命令行</h2>
      <p>打开作业目录，在终端运行下方命令，按提示粘贴密钥。密钥仅用于 CS 61A 查分和提交，九份作业共用，30 天有效。</p>
      <pre>python3 mograde.py login</pre>
      <a v-if="!data?.label" class="primary" :href="login">用 GitHub 登录</a>
      <template v-else>
        <div class="flex">
          <button v-if="!key" class="primary" :disabled="busy" @click="refresh('issue')">{{data.active?'重新生成':'生成密钥'}}</button>
          <button v-if="data.active" class="btn" :disabled="busy" @click="refresh('revoke')">撤销密钥</button>
        </div>
        <div v-if="key" class="secret"><input readonly aria-label="CS 61A 密钥" :value="key" @focus="($event.target as HTMLInputElement).select()"/><button @click="copy"><Copy :size="14"/>{{copied?'已复制':'复制'}}</button></div>
        <p>密钥仅显示一次。请勿写入源码或分享给他人。</p>
      </template>
    </template>
    <p v-if="error" role="alert">{{error}}</p>
  </div>
</dialog>
</template>

<style scoped>
.berkeley .assignments{flex-wrap:wrap}
.berkeley .assignments a{padding:6px 10px;font-size:14px}
.berkeley h1{flex-wrap:wrap;font-size:clamp(29px,4vw,43px)}
.berkeley .topic code,.berkeley .log,.extra-cases{overflow-wrap:anywhere;white-space:normal}
.berkeley .log>div{font:12px/1.6 var(--mono)}
@media(max-width:900px){
  .berkeley .course-nav{align-items:flex-start;flex-direction:column}
  .berkeley .assignments{display:grid;grid-template-columns:repeat(5,1fr);width:100%}
  .berkeley .assignments a{padding:5px}
}
</style>
