<script setup lang="ts">
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { ArrowUpRight, History, ListChecks, ChevronRight, CircleCheck, Copy, KeyRound, RefreshCw, X, BookOpen, LogOut, GitBranch } from 'lucide-vue-next'
import { problems, type Problem } from '../worker/grade'

type Dashboard = {
  label:string|null, guest:boolean, github:boolean, ready:boolean, active:boolean,
  scores:{problem:Problem, best:number, attempts:number}[],
  history:{id:number,problem:Problem,passed:number,total:number,checks:string,created:number}[]
}
const names:Record<Problem,string> = {
  add:'加法与单元测试',parse_mnist:'读取 MNIST 数据',softmax_loss:'Softmax 损失',
  softmax_regression_epoch:'Softmax 回归与 SGD',nn_epoch:'两层神经网络',
  softmax_regression_epoch_cpp:'C++ 版 Softmax 回归'
}
const data = ref<Dashboard>()
const error = ref('')
const busy = ref(false)
const historyTab = ref(false)
const token = ref('')
const selected = ref<Problem | null>(null)
const modal = ref<HTMLDialogElement>()
const copied = ref('')
const origin = location.origin
const local = ['localhost','127.0.0.1'].includes(location.hostname)
const notebooks = 'https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw0/'
const colab = notebooks + 'hw0-mograde.ipynb'
const original = notebooks + 'hw0-zh.ipynb'
const rows = computed(() => (Object.keys(problems) as Problem[]).map((id,i) => {
  const item = data.value?.scores.find(s=>s.problem===id)
  return {id, index:i+1, title:names[id], total:problems[id], best:item?.best??0, attempts:item?.attempts??0}
}))
const count = computed(()=>rows.value.filter(x=>x.best===x.total).length)
const score = computed(()=>rows.value.reduce((sum,x)=>sum+x.best,0))
const available = computed(()=>data.value?.ready && !busy.value)
const problem = computed(()=>rows.value.find(r=>r.id===selected.value))
const latest = computed(()=>data.value?.history.find(entry=>entry.problem===selected.value))
const command = computed(()=>{
  const id = selected.value || 'all'
  const make = ['all','softmax_regression_epoch_cpp'].includes(id)
  const fetch = 'curl -fsSL '+origin+'/mograde.py -o /tmp/mograde.py'
  if (local) return [fetch, ...(make ? ['make'] : []),
    'python3 /tmp/mograde.py '+id+' --server '+origin].join('\n')
  return [
    'import getpass, os, subprocess, sys',
    "subprocess.run("+JSON.stringify(fetch.split(' '))+", check=True)",
    ...(make ? ["subprocess.run(['make'], check=True)"] : []),
    "subprocess.run([sys.executable, '/tmp/mograde.py', '"+id+"',",
    "    '--server', '"+origin+"'],",
    "    env={**os.environ, 'MOGRADE_TOKEN': getpass.getpass('MoGrade 密钥 ')}).returncode"
  ].join('\n')
})

async function api<T = {token?:string}>(path:string, post=false){
  const res=await fetch('/api/'+path,post?{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'}:{})
  const json=await res.json() as T & {error?:string}
  if(!res.ok) throw new Error(json.error)
  return json
}
let refreshing = false
async function autoRefresh(){
  if(document.hidden || busy.value || refreshing) return
  refreshing = true
  try {
    const current = await api<Dashboard>('dashboard')
    if (!busy.value) data.value = current
  } catch {
    // 网络恢复后在下一次切回页面时重试，保留已显示的成绩。
  } finally { refreshing = false }
}
async function update(action=''){
  if (busy.value) return
  busy.value=true
  error.value=''
  try {
    if(action==='token' && !data.value?.label) await api('guest',true)
    if(action) {
      const response=await api(action,true)
      token.value=response.token||''
    }
    data.value=await api<Dashboard>('dashboard')
  }catch(e){error.value=e instanceof Error ? e.message : '请检查网络后重试'}
  finally{busy.value=false}
}
function open(id:Problem|null=null){
  selected.value=id
  copied.value=''
  if(!modal.value?.open) modal.value?.showModal()
  modal.value?.scrollTo(0,0)
}
async function copy(text:string,what:string){
  try{ await navigator.clipboard.writeText(text); copied.value=what }
  catch {error.value='请手动选中并复制内容'}
}
function logout(){
  if(data.value?.guest && !confirm('退出后无法恢复本机访客记录，确认退出吗？'))return
  update('logout')
}
function timestamp(t:number){
  return new Date(t*1000).toLocaleString('zh-CN',{month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit'})
}
let timer: number
function handleLink(){
  if(location.hash==='#key'){
    history.replaceState(null,'',location.pathname)
    open()
  }
}
onMounted(async()=>{
  document.addEventListener('visibilitychange',autoRefresh)
  window.addEventListener('focus',autoRefresh)
  window.addEventListener('hashchange',handleLink)
  timer=window.setInterval(()=>{
    if(data.value?.active) autoRefresh()
  },30000)
  await update()
  handleLink()
  if(location.search.includes('error=oauth')) {
    error.value='GitHub 登录未完成，请重试。'
    history.replaceState(null,'','/')
  }
})
onUnmounted(()=>{
  document.removeEventListener('visibilitychange',autoRefresh)
  window.removeEventListener('focus',autoRefresh)
  window.removeEventListener('hashchange',handleLink)
  window.clearInterval(timer)
})
</script>

<template>
<header><nav>
  <a class="brand" href="/"><img src="/plane.svg" alt="" width="37" height="37"/>MoGrade</a>
  <div class="flex">
    <a class="source" href="https://github.com/moxiao11/testTools" target="_blank" rel="noopener"><GitBranch :size="16"/> GitHub</a>
    <template v-if="data?.label">
      <span class="user">{{data.label}}</span>
      <button class="icon" aria-label="退出" title="退出" @click="logout"><LogOut :size="16"/></button>
    </template>
    <a v-else-if="data?.github" class="btn" href="/api/github">GitHub 登录</a>
    <a class="btn original" :href="original" target="_blank" rel="noopener">直译版 <ArrowUpRight :size="14"/></a>
  </div>
</nav></header>

<main>
  <section class="hero">
    <div class="intro">
      <div class="eyebrow">CMU 10-414/714 <span>✦</span> DEEP LEARNING SYSTEMS</div>
      <h1>深度学习系统 <i>HW0</i></h1>
      <p>{{count===6?'六题全部通过，下一站见！':count>0?'继续上次的进度，再过一题。':'从一行加法开始，亲手写出你的第一个神经网络。'}}</p>
      <div class="flex actions">
        <a class="primary" :href="colab" target="_blank" rel="noopener"><BookOpen :size="16"/> 在 Colab 做题 <ArrowUpRight :size="14"/></a>
        <button class="btn" :disabled="!available" @click="open()"><KeyRound :size="16"/> {{data?.active?'管理密钥':'获取密钥'}}</button>
      </div>
    </div>
    <img class="student" src="/after-class.webp" alt="" width="1536" height="1024" fetchpriority="high"/>
  </section>
  <aside>
    <strong>完成进度</strong>
    <span class="big">{{count}} <small>/ 6 题</small></span>
    <div class="bars"><div v-for="row in rows" :key="row.id"><div :style="{width:row.best/row.total*100+'%'}"></div></div></div>
    <span>已通过 <strong>{{ score }} / 23</strong> 个检查点</span>
  </aside>
  <p class="note" v-if="data && !data.ready">本站尚未加载 HW0 评分基准，请联系站点管理员。</p>
  <p class="note" role="alert" v-if="error">{{error}}</p>
  <div class="tabs">
    <button :class="{chosen:!historyTab}" @click="historyTab=false"><ListChecks :size="18"/>作业题目</button>
    <button :class="{chosen:historyTab}" @click="historyTab=true"><History :size="17"/>提交记录</button>
    <button class="refresh" :disabled="busy" @click="update()"><RefreshCw :size="14"/> {{busy?'加载中':'刷新'}}</button>
  </div>
  <section class="panel" v-if="!historyTab">
    <div class="grid labels"><span>题目</span><span>最佳成绩</span><span>状态</span><span></span></div>
    <button class="grid item" :class="{complete:r.best===r.total}" v-for="r in rows" :key="r.id" @click="open(r.id)">
      <span class="topic"><b>0{{r.index}}</b><span>{{r.title}}<code>{{r.id.replaceAll("_","_\u200b")}}</code></span></span>
      <span class="points">{{r.attempts ? r.best : '–'}} <em>/ {{r.total}}</em></span>
      <span class="badge" :class="{done:r.best===r.total,partial:r.attempts && r.best<r.total}">
        <CircleCheck v-if="r.best===r.total" :size="14"/>
        {{r.best===r.total?'已通过':r.attempts?'未通过':'未提交'}}
      </span>
      <ChevronRight class="arrow" :size="17"/>
    </button>
  </section>
  <section class="panel" v-else>
    <p class="empty" v-if="!data?.history.length">在 Colab 中运行提交单元后，这里会显示各检查点的结果。</p>
    <div class="log" v-for="record in data?.history" :key="record.id">
      <span>{{names[record.problem]}}<code>{{timestamp(record.created)}}</code></span>
      <div class="flex"><span v-for="(ok,i) in JSON.parse(record.checks)" :key="i" :class="ok?'yes':'no'"
        :title="'第 '+(Number(i)+1)+' 项'">{{ok?'✓':'×'}}</span></div>
      <span>{{record.passed}} / {{record.total}}</span>
    </div>
  </section>
  <footer>非官方自测 · {{ historyTab ? '显示最近 30 次提交' : '每题按单次最佳成绩统计' }}<span>HW0 / 6486205</span></footer>
</main>

<dialog ref="modal" @close="token='';copied=''" @click.self="modal?.close()">
  <div class="inner">
    <button class="close icon" aria-label="关闭" @click="modal?.close()"><X :size="20"/></button>
    <div class="eyebrow">HW0 / {{problem ? 'QUESTION 0'+problem.index : 'MOGRADE'}}</div>
    <template v-if="problem">
      <h2>{{problem.title}}</h2>
      <code>{{problem.id}}</code>
      <p v-if="problem.attempts">最佳成绩 {{problem.best}} / {{problem.total}} · 已提交 {{problem.attempts}} 次</p>
      <div v-if="latest" class="checks">
        <span>上次提交</span>
        <span v-for="(ok,i) in JSON.parse(latest.checks)" :key="i" :class="ok?'yes':'no'">{{Number(i)+1}} {{ok?'✓':'×'}}</span>
      </div>
      <p>在自己的 Colab 副本中完成第 {{problem.index}} 题，先运行本地测试，再运行这道题下面的提交单元。{{problem.index===6?'本地测试单元会先执行 make 编译扩展。':''}}</p>
      <p>首次使用先运行开头的环境准备单元，在第 1 题连接 MoGrade，当前运行时只需连接一次。</p>
      <div class="flex">
        <a class="primary" :href="colab+'#scrollTo=hw0-q'+problem.index" target="_blank" rel="noopener">查看第 {{problem.index}} 题 <ArrowUpRight :size="14"/></a>
        <button class="btn" @click="open()"><KeyRound :size="15"/>{{data?.active?'管理密钥':'获取密钥'}}</button>
      </div>
    </template>
    <template v-else>
      <h2>连接 Colab</h2>
      <p>在自测版第 1 题运行 <span class="inline">mograde.login()</span>，把密钥粘贴到隐藏输入框。连接后，每道题运行自带的提交单元即可。</p>
      <p v-if="!data?.label || data.guest">访客成绩关联此浏览器，有效期 30 天。清除 Cookie 或退出后无法找回进度。<a v-if="data?.github && !data.label" href="/api/github">使用 GitHub 登录</a></p>
      <p v-if="data?.active && !token">已有有效密钥。已连接的运行时可以继续提交，无需每题重置。重置后旧密钥立即失效。</p>
      <div class="flex">
        <button v-if="!token" class="primary" :disabled="!available" @click="update('token');copied=''"><KeyRound :size="15"/>{{data?.active?'重置':'生成'}}密钥</button>
        <button v-if="data?.active" class="icon" :disabled="busy" @click="update('revoke')">撤销密钥</button>
      </div>
      <div class="secret" v-if="token">
        <input readonly :value="token" aria-label="提交密钥" @focus="($event.target as HTMLInputElement).select()"/>
        <button @click="copy(token,'key')"><Copy :size="14"/>{{copied==='key'?'已复制':'复制'}}</button>
      </div>
      <p>密钥仅显示一次，24 小时有效。请勿写入代码或分享给他人。</p>
      <p v-if="local">本地开发模式请用下方终端命令。公开的 Colab 自测版默认连接线上成绩页。</p>
      <a v-else class="launch" :href="colab" target="_blank" rel="noopener">打开 Colab 自测版 <ArrowUpRight :size="15"/></a>
    </template>
    <details :open="local">
      <summary>{{local?'本机终端命令':'仍在使用直译版？'}}</summary>
      <p>在已安装课程依赖的 HW0 根目录{{local?'运行命令':'新建代码单元，粘贴并运行以下命令'}}。{{problem?'只提交当前题。':'此命令提交全部六题。'}}自测版已内置提交单元，无需复制。</p>
      <pre>{{command}}</pre>
      <button class="btn" @click="copy(command,'command')"><Copy :size="14"/>{{copied==='command'?'已复制':'复制命令'}}</button>
    </details>
    <button class="back" @click="modal?.close(); update()">返回成绩页</button>
    <p v-if="error" class="note">{{error}}</p>
  </div>
</dialog>
</template>
