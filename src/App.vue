<script setup lang="ts">
import SourceSync from './SourceSync.vue'
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { ArrowUpRight, History, ListChecks, ChevronRight, CircleCheck, Copy, KeyRound, RefreshCw, X, BookOpen, LogOut, GitBranch } from 'lucide-vue-next'
import { problems as hw0 } from '../worker/grade'
import { courseFor, courses, totals } from '../worker/course'

type Problem = string
const requested = new URLSearchParams(location.search).get('hw')
const hw = requested && courseFor(requested) ? requested : 'hw0'
const course = courseFor(hw)
const label = hw.toUpperCase()
const isExtra = new URLSearchParams(location.search).get('track') === 'extra'
const trackQuery = isExtra ? '&track=extra' : ''
const page = (id:string, extra=isExtra) => id==='hw0' && !extra ? '/' : '/?hw='+id+(extra?'&track=extra':'')
const dashboard = 'dashboard?hw=' + hw + trackQuery
const githubLogin = '/api/github?hw=' + hw + trackQuery
const regular:Record<string,number> = course ? totals(course) : hw0
const intro: Record<string,string> = {
  hw0:'从一行加法开始，亲手写出你的第一个神经网络。',
  hw1:'从一次加法出发，搭出自己的自动微分引擎。',
  hw2:'把层和优化器拼起来，训练一个 MLP ResNet。',
  hw3:'从数组的步长，到 GPU 上的矩阵乘法。',
  hw4:'用自己写的框架，给图像分类、预测下一个词。'
}
document.title = label + (isExtra ? ' · MoGrade 加测' : ' · MoGrade 自测')

type Dashboard = {
  label:string|null, guest:boolean, github:boolean, ready:boolean, active:boolean,
  extra?: Record<string, {title:string,cases:string[]}>
  scores:{problem:Problem, best:number, attempts:number}[],
  history:{id:number,problem:Problem,passed:number,total:number,checks:string,created:number}[]
}
const names:Record<Problem,string> = course ? Object.fromEntries(
  Object.entries(course.groups).map(([id,g])=>[id,g.title])) : {
  add:'加法与单元测试',parse_mnist:'读取 MNIST 数据',softmax_loss:'Softmax 损失',
  softmax_regression_epoch:'Softmax 回归与 SGD',nn_epoch:'两层神经网络',
  softmax_regression_epoch_cpp:'C++ 版 Softmax 回归'
}
const data = ref<Dashboard>()
const error = ref('')
const busy = ref(false)
const historyTab = ref(false)
const token = ref('')
const readSource = ref(true)
const account = computed(()=>data.value?.guest ? undefined : data.value?.label || undefined)
const selected = ref<Problem | null>(null)
const modal = ref<HTMLDialogElement>()
const copied = ref('')
const origin = location.origin
const local = ['localhost','127.0.0.1'].includes(location.hostname)
const notebook = 'moxiao11/CMU10-414-714/blob/main/'+hw+'/'+hw
const colab = 'https://colab.research.google.com/github/' + notebook + '-local.ipynb'
const start = colab + (isExtra ? '#scrollTo='+hw+'-extra' : '')
const original = 'https://github.com/' + notebook + '-zh.ipynb'
const rows = computed(() => {
  const extras = data.value?.extra ?? {}
  return Object.keys(isExtra ? extras : regular).map((id,i) => {
    const item = data.value?.scores.find(s=>s.problem===id)
    return {id, index:i+1, title:extras[id]?.title ?? names[id],
      total:extras[id]?.cases.length ?? regular[id], cases:extras[id]?.cases,
      best:item?.best ?? 0, attempts:item?.attempts ?? 0}
  })
})
const total = computed(()=>rows.value.reduce((sum,x)=>sum+x.total,0))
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
  const res=await fetch('/api/'+path,post?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(path==='token' && account.value ? {readSource:readSource.value} : {})}:{})
  const json=await res.json() as T & {error?:string}
  if(!res.ok) throw new Error(json.error)
  return json
}
let refreshing = false
async function autoRefresh(){
  if(document.hidden || busy.value || refreshing) return
  refreshing = true
  try {
    const current = await api<Dashboard>(dashboard)
    if (!busy.value) {
      if (current.label !== data.value?.label || current.guest !== data.value?.guest) {
        token.value = ''
        copied.value = ''
      }
      data.value = current
    }
  } catch {
    // Keep the displayed scores and retry when the page regains focus.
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
    data.value=await api<Dashboard>(dashboard)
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
    history.replaceState(null,'',location.pathname+location.search)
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
  if(new URLSearchParams(location.search).get('error')==='oauth') {
    error.value='GitHub 登录未完成，请重试。'
    history.replaceState(null,'',page(hw))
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
    <a class="btn" href="/?hw=cs61a-hw01">CS 61A</a>
    <a class="btn" href="/?hw=cs61b-hw01">CS 61B</a>
    <a class="btn" href="/?hw=csapp-datalab">CS:APP</a>
    <a class="source" href="https://github.com/moxiao11/testTools" target="_blank" rel="noopener"><GitBranch :size="16"/> 源码</a>
    <a v-if="data?.github && (!data.label || data.guest)" class="btn github-login" :href="githubLogin">GitHub 登录</a>
    <template v-if="data?.label && !(data.github && data.guest)">
      <span class="user" :title="data.label">{{data.guest ? data.label : '@'+data.label}}</span>
      <button class="icon" aria-label="退出" title="退出" @click="logout"><LogOut :size="16"/></button>
    </template>
    <a class="btn original" :href="original" target="_blank" rel="noopener">直译版 <ArrowUpRight :size="14"/></a>
  </div>
</nav></header>

<main>
  <div class="course-nav">
    <div class="assignments" aria-label="切换作业">
      <a v-for="id in ['hw0',...Object.keys(courses)]" :key="id" :href="page(id)"
         :aria-current="hw===id?'page':undefined">{{id.toUpperCase()}}</a>
    </div>
    <div class="tracks" aria-label="测评类型">
      <a :href="page(hw,false)" :aria-current="!isExtra?'true':undefined">原题</a>
      <a :href="page(hw,true)" :aria-current="isExtra?'true':undefined">加测</a>
    </div>
  </div>
  <section class="hero">
    <div class="intro">
      <div class="eyebrow">CMU 10-414/714 <span>✦</span> DEEP LEARNING SYSTEMS</div>
      <h1>深度学习系统 <i>{{label}}</i></h1>
      <p v-if="isExtra">{{total && score===total ? '加测全部通过！' : 'MoGrade 加测 · 用小样本检查边界情况。'}}</p>
      <p v-else>{{count===rows.length?'全部通过，下一站见！':count>0?'继续上次的进度，再过一题。':intro[hw]}}</p>
      <div class="flex actions">
        <a class="primary" :href="start" target="_blank" rel="noopener"><BookOpen :size="16"/> {{isExtra?'在 Colab 加测':'在 Colab 做题'}} <ArrowUpRight :size="14"/></a>
        <button class="btn" :disabled="!available" @click="open()"><KeyRound :size="16"/> {{data?.active?'管理密钥':'获取密钥'}}</button>
      </div>
    </div>
    <img class="student" src="/after-class.webp" alt="" width="1536" height="1024" fetchpriority="high"/>
  </section>
  <aside>
    <strong>{{isExtra?'加测进度':'完成进度'}}</strong>
    <span class="big">{{count}} <small>/ {{ rows.length }} {{ isExtra ? '组' : course ? '项' : '题' }}</small></span>
    <div class="bars"><div v-for="row in rows" :key="row.id"><div :style="{width:row.best/row.total*100+'%'}"></div></div></div>
    <span>已通过 <strong>{{ score }} / {{ total }}</strong> 个检查点</span>
  </aside>
  <p class="caption" v-if="isExtra">加测单独计分，不影响原题成绩。确认同步完成后，运行末尾的「MoGrade 加测」单元即可，无需 GPU。{{hw==='hw3'||hw==='hw4'?'请先编译 CPU 后端。':''}}</p>
  <p class="caption" v-else-if="course">成绩来自 Colab 运行的课程公开测试，每个测试函数计一个检查点。{{hw==='hw3'?'CUDA 项需切换到 GPU 后重新编译。':hw==='hw4'?'没有 GPU 时仅统计必测用例。':''}}</p>
  <p class="note" v-if="data && !data.ready">本站尚未加载 HW0 评分基准，请联系站点管理员。</p>
  <p class="note" role="alert" v-if="error">{{error}}</p>
  <SourceSync :key="account" :account="account" :login="githubLogin" :hw="hw"/>
  <div class="tabs">
    <button :class="{chosen:!historyTab}" @click="historyTab=false"><ListChecks :size="18"/>{{isExtra?'加测项目':'作业题目'}}</button>
    <button :class="{chosen:historyTab}" @click="historyTab=true"><History :size="17"/>{{isExtra?'加测记录':'提交记录'}}</button>
    <button class="refresh" :disabled="busy" @click="update()"><RefreshCw :size="14"/> {{busy?'加载中':'刷新'}}</button>
  </div>
  <section class="panel" v-if="!historyTab">
    <div class="grid labels"><span>题目</span><span>最佳成绩</span><span>状态</span><span></span></div>
    <button class="grid item" :class="{complete:r.best===r.total}" v-for="r in rows" :key="r.id" @click="open(r.id)">
      <span class="topic"><b>{{String(r.index).padStart(2,'0')}}</b><span>{{r.title}}<code>{{r.id.replaceAll("_","_\u200b")}}</code></span></span>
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
      <span>{{data?.extra?.[record.problem]?.title ?? names[record.problem]}}<code>{{timestamp(record.created)}}</code></span>
      <div class="flex"><span v-for="(ok,i) in JSON.parse(record.checks)" :key="i" :class="ok?'yes':'no'"
        :title="data?.extra?.[record.problem]?.cases[Number(i)] ?? '第 '+(Number(i)+1)+' 项'">{{ok?'✓':'×'}}</span></div>
      <span>{{record.passed}} / {{record.total}}</span>
    </div>
  </section>
  <footer>非官方自测 · {{ historyTab ? '显示最近 30 次提交' : '每题按单次最佳成绩统计' }}<span>{{label}} / {{isExtra?'EXTRA':course?.version.split('-')[1] ?? '6486205'}}</span></footer>
</main>

<dialog ref="modal" @close="token='';copied=''" @click.self="modal?.close()">
  <div class="inner">
    <button class="close icon" aria-label="关闭" @click="modal?.close()"><X :size="20"/></button>
    <div class="eyebrow">{{label}} / {{problem ? (isExtra?'EXTRA ':'QUESTION ')+String(problem.index).padStart(2,'0') : 'MOGRADE'}}</div>
    <template v-if="problem">
      <h2>{{problem.title}}</h2>
      <code>{{problem.id}}</code>
      <p v-if="problem.attempts">最佳成绩 {{problem.best}} / {{problem.total}} · 已提交 {{problem.attempts}} 次</p>
      <template v-if="isExtra">
        <ul class="extra-cases">
          <li v-for="(title,i) in problem.cases" :key="title">
            <span v-if="latest" :class="JSON.parse(latest.checks)[i]?'yes':'no'">{{JSON.parse(latest.checks)[i]?'通过':'未过'}}</span>
            <b v-else>{{i+1}}</b> {{title}}
          </li>
        </ul>
        <p>{{latest?'列表显示上次提交的结果。':''}}连接 MoGrade 后，运行加测单元，或在作业目录单独运行这一组。</p>
        <pre>!python3 -m mograde extra {{hw}} -k {{problem.id}}</pre>
      </template>
      <div v-else-if="latest" class="checks">
        <span>上次提交</span>
        <span v-for="(ok,i) in JSON.parse(latest.checks)" :key="i" :class="ok?'yes':'no'" :title="course && Object.keys(course.groups[problem.id].tests)[Number(i)]">{{Number(i)+1}} {{ok?'✓':'×'}}</span>
      </div>
      <p v-if="!isExtra && course">先运行「环境准备」「载入代码」并连接 MoGrade。MoGrade 同步模式会在提交前读取最新代码，Colab 会重新运行公开测试，按测试函数同步结果。</p>
      <p v-else-if="!isExtra">在本机完成第 {{problem.index}} 题。同步后先运行测试，再运行这道题下面的提交单元。{{problem.index===6?'本地测试单元会先执行 make 编译扩展。':''}}</p>
      <p v-if="!isExtra && !course">首次使用先运行「环境准备」和「载入代码」，在第 1 题连接 MoGrade，当前运行时只需连接一次。</p>
      <div class="flex">
        <a class="primary" :href="colab+'#scrollTo='+hw+(isExtra?'-extra-':'-q')+problem.index" target="_blank" rel="noopener">查看第 {{problem.index}} {{isExtra?'组':course?'项':'题'}} <ArrowUpRight :size="14"/></a>
        <button class="btn" @click="open()"><KeyRound :size="15"/>{{data?.active?'管理密钥':'获取密钥'}}</button>
      </div>
    </template>
    <template v-else>
      <h2>连接 Colab</h2>
      <p>在本地同步版运行「环境准备」和「载入代码」，选择 MoGrade 云端同步。将下方生成的密钥粘贴到隐藏输入框。五份作业共用，切换 Google 账号也能使用。</p>
      <p v-if="!account">云端同步需要 GitHub 登录。访客可以用 Drive 或手动上传，再运行笔记本的连接单元。</p>
      <label v-if="account && !token"><input type="checkbox" v-model="readSource"/> 允许该密钥读取我的 HW0–HW4 源码并提交成绩</label>
      <p v-if="account && !token">旧版提交密钥没有读取权限。首次使用同步请重新生成，取消勾选可只授权评分。</p>
      <template v-if="!data?.label || data.guest">
        <p v-if="data?.github"><a :href="githubLogin+'&back=key'">使用 GitHub 登录</a>，换设备也能查看账号成绩。访客记录单独保留，登录后请用账号密钥重新连接 Colab。</p>
        <p>访客进度仅保存在此浏览器对应的访客账号中，最长 30 天。清除 Cookie 或退出访客后无法找回。<button v-if="data?.guest && data.github" class="back-guest" @click="logout">退出访客</button></p>
      </template>
      <p v-else>使用此处的密钥提交，成绩将保存到 GitHub 账号 @{{data.label}} 对应的 MoGrade 记录中。</p>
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
      <p v-if="local && !course && !isExtra">本地开发模式请用下方终端命令。公开的 Colab 本地同步版默认连接线上成绩页。</p>
      <a v-else class="launch" :href="start" target="_blank" rel="noopener">打开 Colab 本地同步版 <ArrowUpRight :size="15"/></a>
    </template>
    <details v-if="!course && !isExtra" :open="local">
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
