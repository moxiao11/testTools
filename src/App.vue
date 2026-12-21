<script setup lang="ts">
import { computed, ref, onMounted } from 'vue'
import { ArrowUpRight, History, ListChecks, ChevronRight, CircleCheck, Copy, KeyRound, RefreshCw, Terminal, X, BookOpen, LogOut, GitBranch } from 'lucide-vue-next'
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
const selected = ref<Problem|'all'>('add')
const modal = ref<HTMLDialogElement>()
const copied = ref('')
const origin = location.origin
const local = ['localhost','127.0.0.1'].includes(location.hostname)
const colab = 'https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw0/hw0-zh.ipynb'
const rows = computed(() => (Object.keys(problems) as Problem[]).map((id,i) => {
  const item = data.value?.scores.find(s=>s.problem===id)
  return {id, index:i+1, title:names[id], total:problems[id], best:item?.best??0, attempts:item?.attempts??0}
}))
const count = computed(()=>rows.value.filter(x=>x.best===x.total).length)
const score = computed(()=>rows.value.reduce((sum,x)=>sum+x.best,0))
const available = computed(()=>data.value?.ready && !busy.value)
const command = computed(()=>{
  const make = ['all','softmax_regression_epoch_cpp'].includes(selected.value)
  const fetch = 'curl -fsSL '+origin+'/mograde.py -o /tmp/mograde.py'
  if (local) return [fetch, ...(make ? ['make'] : []),
    'python3 /tmp/mograde.py '+selected.value+' --server '+origin].join('\n')
  return [
    'import getpass, os, subprocess, sys',
    "subprocess.run("+JSON.stringify(fetch.split(' '))+", check=True)",
    ...(make ? ["subprocess.run(['make'], check=True)"] : []),
    "subprocess.run([sys.executable, '/tmp/mograde.py', '"+selected.value+"',",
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
function open(id:Problem|'all'){
  selected.value=id
  copied.value=''
  modal.value?.showModal()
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
onMounted(async()=>{
  await update()
  if(location.search.includes('error=oauth')) {
    error.value='GitHub 登录未完成，请重试。'
    history.replaceState(null,'','/')
  }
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
    <button v-else class="btn" :disabled="!available" @click="open('add')"><KeyRound :size="15"/> 获取密钥</button>
  </div>
</nav></header>

<main>
  <section class="hero">
    <div class="intro">
      <div class="eyebrow">CMU 10-414/714 <span>✦</span> DEEP LEARNING SYSTEMS</div>
      <h1>深度学习系统 <i>HW0</i></h1>
      <p>{{count===6?'六题全部通过，下一站见！':count>0?'继续上次的进度，再过一题。':'从一行加法开始，亲手写出你的第一个神经网络。'}}</p>
      <div class="flex actions">
        <button class="primary" :disabled="!available" @click="open(rows.find(r=>r.best!==r.total)?.id??'all')"><Terminal :size="18"/> 提交自测</button>
        <a class="btn" :href="colab" target="_blank" rel="noopener"><BookOpen :size="16"/> 中文作业 <ArrowUpRight :size="14"/></a>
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
    <p class="empty" v-if="!data?.history.length">还没有提交记录。完成第一道题后，在这里查看结果。</p>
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
    <div class="eyebrow">HW0 / 自测</div>
    <h2>{{local?'在本机终端提交':'在 Colab 提交'}}</h2>
    <label for="problem">选择题目</label>
    <select id="problem" v-model="selected" @change="copied=''">
      <option v-for="r in rows" :key="r.id" :value="r.id">0{{r.index}} · {{r.title}}</option>
      <option value="all">全部六题</option>
    </select>
    <h3>1. 获取提交密钥</h3>
    <p v-if="!data?.label">生成密钥将启用本机访客模式，访客会话有效期为 30 天，清除 Cookie 后无法找回进度。<a v-if="data?.github" href="/api/github">使用 GitHub 登录</a></p>
    <p v-if="data?.active">已启用密钥。重新生成后，旧密钥将立即失效。</p>
    <div class="flex">
      <button class="btn" :disabled="!available" @click="update('token');copied=''"><KeyRound :size="15"/>{{data?.active?'重置':'生成'}}密钥</button>
      <button v-if="data?.active" class="icon" @click="update('revoke')">撤销密钥</button>
    </div>
    <div class="secret" v-if="token">
      <input readonly :value="token" aria-label="提交密钥" @focus="($event.target as HTMLInputElement).select()"/>
      <button @click="copy(token,'key')">{{copied==='key'?'已复制':'复制'}}</button>
    </div>
    <p>密钥有效期 24 小时，只在此处显示一次。请勿写入笔记本或分享给他人。</p>
    <h3>2. 运行命令</h3>
    <p>在已安装课程依赖的 HW0 根目录运行，按提示粘贴密钥。{{local?'本地服务只支持本机终端，云端 Colab 无法访问。':'请在新的代码单元里执行，保留原来的作业单元。'}}</p>
    <pre>{{command}}</pre>
    <button class="primary" @click="copy(command,'command')"><Copy :size="14"/>{{copied==='command'?'已复制':'复制命令'}}</button>
    <button class="back" @click="modal?.close(); update()">已提交，刷新成绩</button>
    <p v-if="error" class="note">{{error}}</p>
  </div>
</dialog>
</template>
