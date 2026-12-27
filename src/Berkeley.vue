<script setup lang="ts">
import CourseLinks from './CourseLinks.vue'
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { ArrowUpRight, BookOpen, ChevronRight, CircleCheck, Copy, Download, History, KeyRound, ListChecks, LogOut, RefreshCw, X } from 'lucide-vue-next'
import PersonalProgress from './PersonalProgress.vue'
import { assignments as pythonAssignments, javaAssignments, systemAssignments, architectureAssignments, osAssignments, originalExtra } from '../worker/cs61a'

const props=defineProps<{hw:string}>()
const id=props.hw
const category=id.split('-')[0]
const isJava=category==='cs61b'
const isC=category==='cs61c'
const isMIT=category==='6s081'
const isRiscv=isC||isMIT
const isSystems=category==='csapp'||isRiscv
const prefix=category+'-'
const api=(category.startsWith('cs61')?category.slice(2):category)+'/'
const courseName=isMIT?'MIT 6.S081':isC?'CS 61C':isSystems?'CS:APP':isJava?'CS 61B':'CS 61A'
const assignments=isMIT?osAssignments:isC?architectureAssignments:isSystems?systemAssignments:isJava?javaAssignments:pythonAssignments
const hw=id.slice(prefix.length)
const course=assignments[id]
const manual=course.mode==='manual'
const archived=course.mode==='archive'
const localOnly=isC && Object.values(course.course).every(g=>g.optional)
const sections=isC?[['HW','hw01'],['Lab','lab00'],['Project','proj1']]:isJava?[['HW','hw01'],['Lab','lab02'],['Project','proj0']]:[
  ['HW','hw01'], ['Lab','lab00'], ['Project','hog'], ['Contest','hog-contest']
]
const sectionOf=(key:string)=>(isSystems&&!isC) || key.startsWith(prefix+'lab')?'Lab':key.startsWith(prefix+'hw')?'HW':key==='cs61a-hog-contest'?'Contest':'Project'
const section=sectionOf(id)
const isLab=section==='Lab'
const siblings=Object.keys(assignments).filter(k=>sectionOf(k)===section && assignments[k].mode!=='archive')
const shortName=(key:string)=>assignments[key].code||key.slice(6).toUpperCase()
const notice=manual?'共五个阶段。仅保存个人登记，不接收程序或日志。'
  :archived?'旧版独立练习，保留原有记录，不计入 CSAPP 进度。'
  :isMIT?'xv6 · 2021 秋季。按原课 make grade 结果记录通过项。'
  :isC&&hw.startsWith('hw')?'本站自测 · 原课作业在 PrairieLearn，本页单独记录中文练习。'
  :isC&&hw==='lab08'?'选做 · 原课矩阵输入与比对脚本，校外由本站生成参考结果。'
  :localOnly?'本站自测 · 核对原课练习的输出，单独记录。'
  :isC?course.lang+' · 本地运行原课测试，按检查点保存结果。'
  :isSystems?course.lang+' · 本机测评，原课公开结果和补测单独统计。':isJava?'Java 25 · 只记录本地检查。基础题采用公开 JUnit 测试或按题面补写的用例，不含校内隐藏测试。':section==='Contest'?'这里只检查策略文件的格式。胜率和名次以原课比赛结果为准。'
  :hw.startsWith('animator')?'Q9–Q11 只检查界面标识，Q12 只检查扩展说明。部署和录像不计入本地记录。'
  :course.directory?'记录公开测试结果。遇到交互题，先按题目提示运行 unlock。':''
const extra=!!course.extra && new URLSearchParams(location.search).get('track')==='extra'
const legacy=!isJava && extra && hw==='hw01' && new URLSearchParams(location.search).get('legacy')==='1'
const groups=legacy ? originalExtra : extra ? course.extra! : course.course
const query='?hw='+id+(extra?'&track=extra':'')+(legacy?'&legacy=1':'')
const login='/api/github'+query+(manual?'':'&back=key')
const blog='https://moxiao11.github.io'
const guide=blog+'/courses/'+id+'/'
const zip=course.directory ? 'https://cs61a.org/fa26/projects/'+course.directory+'/'+course.directory+'.zip'
                           : blog+'/assets/downloads/'+prefix.toUpperCase()+hw+'.zip'
const suffix=extra?' --extra':''
document.title=courseName+' · '+hw.toUpperCase()+' · MoGrade'
type Attempt={problem:string,id:number,checks:string,created:number,passed:number,total:number}
type Data={
  active:boolean,label:string|null,version:string,
  progress?:{passed:number,total:number,supplemental?:{passed:number,total:number},labs:Record<string,{passed:number,total:number}>},
  scores:{problem:string,best:number,attempts:number}[],
  history:Attempt[],latest?:Attempt[]
}
const data=ref<Data>()
const busy=ref(false)
const error=ref('')
const dialog=ref<HTMLDialogElement>()
const selected=ref('')
const key=ref('')
const copied=ref(false)
const historyTab=ref(location.hash==='#history')
const tabHash=computed(()=>historyTab.value?'#history':'')
const historyLogin='/api/github'+query+'&back=history'
function selectTab(showHistory:boolean){
  historyTab.value=showHistory
  history.replaceState(null,'','/'+query+tabHash.value)
}
const rows=computed(()=>Object.entries(groups).map(([q,g])=>{
  const s=data.value?.scores.find(v=>v.problem===q)
  return {...g,q,best:s?.best??0,attempts:s?.attempts??0,total:g.tests.length}
}))
const currentRows=computed(()=>rows.value.filter(row=>!row.archived))
const required=computed(()=>currentRows.value.filter(r=>localOnly||!r.optional))
const passed=computed(()=>required.value.filter(r=>r.best===r.total).length)
const total=computed(()=>required.value.reduce((sum,r)=>sum+r.total,0))
const score=computed(()=>required.value.reduce((sum,r)=>sum+r.best,0))
const active=computed(()=>rows.value.find(r=>r.q===selected.value))
const record=ref<number>()
const failedOnly=ref(false)
const last=computed(()=>{
  const state=data.value
  if(!state)return
  if(record.value!==undefined)return state.history.find(r=>r.id===record.value && r.problem===selected.value)
  return (state.latest??state.history).find(r=>r.problem===selected.value)
})
const more=computed(()=>isSystems && !!data.value?.history.length &&
  data.value.scores.reduce((n,s)=>n+s.attempts,0)>data.value.history.length)
const checks=computed<boolean[]>(()=>last.value ? JSON.parse(last.value.checks) : [])
const visible=computed(()=>(active.value?.tests||[]).map((name,i)=>({
  n:i+1, label:active.value?.labels?.[i] || testName(name), ok:checks.value[i]
})).filter(item=>!last.value || !failedOnly.value || !item.ok))
const testName=(name:string)=>name.split('::').at(-1)!.replace(/^(?:hw|lab)\d+\./,'')
const time=(ts:number)=>new Date(ts*1000).toLocaleString('zh-CN',{month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit'})
async function request<T={key?:string}>(path:string,body?:object){
  const r=await fetch('/api/'+path,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{cache:'no-store'})
  const json=await r.json() as T & {error?:string}
  if(!r.ok)throw Error(json.error || '操作失败')
  return json
}
async function refresh(action?:'issue'|'revoke'|'logout'){
  if(busy.value)return
  if(action==='issue' && data.value?.active && !confirm('重新生成会停用原有的 '+courseName+' 密钥。继续吗？'))return
  if(action==='revoke' && !confirm('撤销后，所有使用此密钥的电脑都要重新登录。继续吗？'))return
  busy.value=true
  error.value=''
  try{
    if(action){
      key.value=''
      copied.value=false
      const res=action==='logout'?await request('logout',{}):await request(api+'key',{action})
      key.value=res.key||''
    }
    const latest=await request<Data>(api+'status'+query)
    const previous=data.value
    if(previous?.label!==latest.label)key.value=''
    if(isSystems && previous?.label && previous.label===latest.label &&
       previous.version===latest.version && previous.history[0]?.id===latest.history[0]?.id &&
       previous.history.length>latest.history.length)latest.history=previous.history
    data.value=latest
  }catch(e){error.value=e instanceof Error?e.message:'网络异常，请刷新'}
  finally{busy.value=false}
}
async function savePersonal(checks:boolean[],previous:number){
  if(!manual || !data.value?.label || busy.value)return
  busy.value=true
  error.value=''
  try{
    await request('csapp/record',{hw:id,version:course.courseVersion,previous,checks})
  }catch(e){
    error.value=e instanceof Error?e.message:'保存失败，请重试'
    const message=error.value
    busy.value=false
    await refresh()
    error.value=message
    return
  }
  busy.value=false
  await refresh()
}
async function loadEarlier(){
  const current=data.value
  const cursor=current?.history.at(-1)?.id
  if(busy.value||!current||!cursor||!more.value)return
  busy.value=true
  error.value=''
  try {
    const results=await request<Data>(api+'status'+query+'&before='+cursor)
    if(results.label!==current.label||results.version!==current.version||!results.history.length){
      data.value=undefined
      throw Error('账号或记录有变化，请刷新。')
    }
    current.history.push(...results.history)
  }catch(e){error.value=e instanceof Error?e.message:'网络异常，请刷新'}
  finally{busy.value=false}
}
function open(q='',attempt?:number){
  selected.value=q
  record.value=attempt
  failedOnly.value=!manual && !!last.value && last.value.passed<last.value.total
  copied.value=false
  dialog.value?.showModal()
  dialog.value?.scrollTo(0,0)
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
  if(!manual && location.hash==='#key')open()
  if(location.search.includes('error=oauth'))error.value='GitHub 授权未完成，请重试。'
  selectTab(historyTab.value)
})
onUnmounted(()=>{window.clearInterval(timer);window.removeEventListener('focus',focus)})
</script>

<template>
<header><nav>
  <a class="brand" href="/"><img src="/plane.svg" width="37" height="37" alt=""/>MoGrade</a>
  <div class="flex">
    <CourseLinks :active="category"/>
    <template v-if="data?.label">
      <span class="user">@{{data.label}}</span>
      <button class="icon" aria-label="退出" @click="refresh('logout')"><LogOut :size="16"/></button>
    </template>
    <a v-else class="btn" :href="historyTab?historyLogin:login">GitHub 登录</a>
  </div>
</nav></header>
<main class="berkeley" :class="{systems:isSystems,manual,architecture:isC,mit:isMIT}">
  <div class="course-nav">
    <div v-if="!isSystems || isC" class="tracks" aria-label="切换作业类型">
      <a v-for="[name,first] in sections" :key="name" :href="'/?hw='+prefix+first+(extra && assignments[prefix+first].extra?'&track=extra':'')+tabHash" :aria-current="section===name?'true':undefined">{{name}}</a>
    </div>
    <div v-if="siblings.length>1" class="assignments" aria-label="切换作业">
      <a v-for="k in siblings" :key="k" :href="'/?hw='+k+(extra?'&track=extra':'')+tabHash" :aria-current="k===id?'page':undefined">{{shortName(k)}}<small v-if="isSystems && data?.label && data.progress?.labs[k]">{{assignments[k].mode==='manual'?'自记 ':''}}{{data.progress.labs[k].passed}} / {{data.progress.labs[k].total}}</small></a>
    </div>
    <div class="tracks" v-if="course.extra" aria-label="切换测评类型">
      <a :href="'/?hw='+id+tabHash" :aria-current="!extra?'true':undefined">{{isJava?'基础':'原题'}}</a>
      <a :href="'/?hw='+id+'&track=extra'+tabHash" :aria-current="extra?'true':undefined">加测</a>
    </div>
  </div>
  <section class="hero">
    <div class="intro">
      <div v-if="isMIT" class="eyebrow">MIT <span>✦</span> 6.S081 · OPERATING SYSTEMS</div>
      <div v-else-if="isSystems && !isC" class="eyebrow">CS:APP <span>✦</span> 第三版 · 实验</div>
      <div v-else class="eyebrow">UC BERKELEY <span>✦</span> {{courseName}} · FALL 2026</div>
      <h1>{{course.title}} <i v-if="section!=='Contest'">{{shortName(id)}}</i></h1>
      <p v-if="notice && !extra">{{notice}}</p>
      <p v-else>{{legacy?'初版加测 · 保留历史成绩，仅供查看。':extra?'本地加测 · '+rows.reduce((n,r)=>n+r.total,0)+' 个检查点，单独计分。'+(hw.startsWith('animator')?'覆盖 Q1–Q8 解释器。':''):course.lang+' · 在本地写代码，按题提交自测结果。'}}</p>
      <div class="flex actions">
        <a class="primary" :href="guide"><BookOpen :size="16"/>{{manual?'实验说明':'中文题面'}}</a>
        <a v-if="!manual" class="btn" :href="zip"><Download :size="16"/>{{course.directory?'原版下载':isC&&hw.startsWith('hw')?'自测包':isRiscv?(isLab?'实验包':'项目包'):'作业包'}}</a>
        <button v-if="!manual" class="btn" @click="open()"><KeyRound :size="16"/>{{data?.active?'管理密钥':'获取密钥'}}</button>
      </div>
    </div>
    <img class="student" src="/after-class.webp" alt="" width="1536" height="1024"/>
  </section>
  <aside>
    <template v-if="isSystems">
      <strong>{{manual?'个人登记':archived?'独立练习':localOnly?'自测最佳':section==='Project'?'本项目通过':'本实验通过'}}</strong>
      <span class="big">{{data?.label ? score : '–'}} <small>/ {{total}} {{manual?'个阶段':'个检查点'}}</small></span>
      <div class="bars"><div v-for="r in required" :key="r.q" :style="{flexGrow:r.total}"><div :style="{width:r.best/r.total*100+'%'}"></div></div></div>
      <span v-if="localOnly && data?.progress?.supplemental">全课自测 <strong>{{data.label ? data.progress.supplemental.passed : '–'}} / {{data.progress.supplemental.total}}</strong> 个检查点</span>
      <span v-else-if="data?.progress">原课公开测评 <strong>{{data.label ? data.progress.passed : '–'}} / {{data.progress.total}}</strong> 个检查点</span>
    </template>
    <template v-else>
    <strong>{{legacy?'初版成绩':extra?'加测必做':'必做进度'}}</strong>
    <span class="big">{{passed}} <small>/ {{required.length}} 题</small></span>
    <div class="bars"><div v-for="r in required" :key="r.q"><div :style="{width:r.best/r.total*100+'%'}"></div></div></div>
    <span>已通过 <strong>{{score}} / {{total}}</strong> 个检查点</span>
    </template>
  </aside>
  <p v-if="manual" class="caption">个人记录不计入公开测评。<a class="inline" :href="blog+'/courses/csapp/'">返回实验目录</a></p>
  <p v-else-if="archived" class="caption">此练习与 <a class="inline" href="/?hw=csapp-attacklab">Attack Lab 的个人记录</a> 相互独立。</p>
  <p v-else-if="isRiscv" class="caption">
    <template v-if="!data?.label"><a class="inline" :href="historyLogin">登录后查看进度</a>。在本机提交前，请先获取本课程密钥。</template>
    <template v-else>每题取单次最佳成绩。</template>
    <template v-if="isMIT">用时和书面题只检查文件格式。</template>
    <template v-else-if="localOnly">自测单独记录。<template v-if="data?.label && data.progress">原课公开测评 {{data.progress.passed}} / {{data.progress.total}}。</template></template>
    <template v-else-if="data?.label && data.progress?.supplemental">全课自测 {{data.progress.supplemental.passed}} / {{data.progress.supplemental.total}}，单独记录。</template>
    <a class="inline" :href="blog+'/courses/'+category+'-frontend/'">环境与提交说明</a>
  </p>
  <p v-else-if="isSystems" class="caption"><template v-if="!data?.label"><a class="inline" :href="historyLogin">登录查看进度</a>。为了保存成绩，请先获取密钥。</template><template v-else>每题取单次最佳成绩。<template v-if="data.progress?.supplemental">全课补测 {{data.progress.supplemental.passed}} / {{data.progress.supplemental.total}}，单独记录。</template></template>点开题目查看检查点和来源。<a class="inline" :href="blog+'/courses/csapp-frontend/'">环境与提交说明</a></p>
  <p v-else-if="legacy" class="caption">这里单独保留初版 8 个检查点的成绩，<a class="inline" :href="'/?hw='+id+'&track=extra'">返回新版加测</a>。</p>
  <p v-else class="caption"><template v-if="course.directory">把中文题面里的测评脚本放进 <code>{{course.directory}}</code>，</template><template v-else>在 {{hw}} 目录<span v-if="isJava">先运行 <code>python3 mograde.py setup</code>，再用 <code>python3 mograde.py test{{suffix}}</code> 离线测试。要保存成绩，</span></template>运行 <code>python3 mograde.py login</code>，再运行 <code>python3 mograde.py submit{{suffix}}</code>。{{rows.length>required.length?'加上 --all 可包含选做题，选做成绩不计入必做进度。':''}}
    <a v-if="!isJava && extra && hw==='hw01'" class="inline" :href="'/'+query+'&legacy=1'">查看初版加测成绩</a></p>
  <p v-if="error" class="note" role="alert">{{error}}</p>
  <div class="tabs" id="history">
    <button :class="{chosen:!historyTab}" @click="selectTab(false)"><ListChecks :size="18"/>{{manual?'个人进度':section==='Project'||course.directory?'测评项目':isLab?'实验题目':'作业题目'}}</button>
    <button :class="{chosen:historyTab}" @click="selectTab(true)"><History :size="17"/>{{manual?'登记历史':'提交记录'}}</button>
    <button class="refresh" :disabled="busy" @click="refresh()"><RefreshCw :size="14"/>刷新</button>
  </div>
  <PersonalProgress v-if="manual && !historyTab" :latest="data?.latest?.[0]" :account="data?.label"
    :login="login" :busy="busy" :labels="groups.q1.labels!" @save="savePersonal"/>
  <section class="panel" v-else-if="!historyTab">
    <div class="grid labels"><span>题目</span><span>最佳成绩</span><span>状态</span><span></span></div>
    <button v-for="r in currentRows" :key="r.q" class="grid item" :class="{complete:r.best===r.total}" @click="open(r.q)">
      <span class="topic"><b>{{r.q.toUpperCase()}}</b><span>{{r.title}}{{r.interactive?' · 交互题':''}}{{r.optional&&!localOnly?(isSystems?' · 单独补测':' · 选做'):''}}<code v-if="isRiscv">python3 mograde.py test {{r.q.slice(1)}}</code><code v-else>{{(extra?course.course[r.q]:r).selectors.join(' · ')}}</code></span></span>
      <span class="points">{{r.attempts?r.best:'–'}} <em>/ {{r.total}}</em></span>
      <span class="badge" :class="{done:r.best===r.total,partial:r.attempts&&r.best<r.total}">
        <CircleCheck v-if="r.best===r.total" :size="14"/>{{r.best===r.total?'已通过':r.attempts?'未通过':'未提交'}}
      </span><ChevronRight class="arrow" :size="17"/>
    </button>
  </section>
  <section class="panel" v-else>
    <p class="empty" v-if="!data">{{busy?'正在读取提交记录…':'暂时无法读取提交记录。'}}</p>
    <p class="empty" v-else-if="!data.label"><a class="inline" :href="historyLogin">用 GitHub 登录</a>，查看你在 {{course.directory||isSystems?course.title:hw.toUpperCase()}} 的{{manual?'个人':isSystems?'测评':extra?'加测':isJava?'基础':'原题'}}记录。</p>
    <p class="empty" v-else-if="!data.history.length">还没有{{manual?'个人':isSystems?'测评':extra?'加测':isJava?'基础':'原题'}}记录。{{manual?'保存后，可以在这里查看每次登记。':'提交后，可以在这里查看每次的结果。'}}</p>
    <button class="log entry" v-for="r in data?.history" :key="r.id" @click="open(r.problem,r.id)">
      <span>{{groups[r.problem].title}}<code>{{time(r.created)}}</code></span>
      <span :class="r.passed===r.total?'yes':'no'">{{r.passed}} / {{r.total}}</span>
      <ChevronRight class="arrow" :size="17"/>
    </button>
    <button v-if="more" :disabled="busy" class="btn earlier" @click="loadEarlier">加载更早记录</button>
  </section>
  <footer>{{manual?'个人进度 · 以最近一次登记为准':'非官方自测 · 每题取单次最佳成绩'}} <a href="/">切换到 CMU 10-414/714</a></footer>
</main>
<dialog ref="dialog" @click.self="dialog?.close()" @close="key=''">
  <div class="inner">
    <button class="close icon" aria-label="关闭" @click="dialog?.close()"><X :size="20"/></button>
    <div class="eyebrow">{{courseName}} / {{hw.toUpperCase()}}</div>
    <template v-if="active">
      <h2>{{active.title}}</h2>
      <p v-if="manual && last">个人登记 · {{time(last.created)}} · {{last.passed}} / {{last.total}}</p>
      <p v-else>检查点 · {{last?(record?time(last.created):'最近一次提交')+' · '+last.passed+' / '+last.total:'尚未提交'}}</p>
      <label v-if="!manual && last && last.passed<last.total" class="filter"><input type="checkbox" v-model="failedOnly"/> 只看未通过的 {{last.total-last.passed}} 项</label>
      <ul class="extra-cases"><li v-for="item in visible" :key="item.n">
        <b>#{{String(item.n).padStart(3,'0')}}</b>
        <span v-if="last" :class="item.ok?'yes':'no'">{{manual?(item.ok?'已登记':'未登记'):(item.ok?'通过':'未过')}}</span>
        {{item.label}}<small v-if="isMIT && active.points">{{active.points[item.n-1]}} 分</small><small v-else-if="isSystems && !manual">{{active.tests[item.n-1].startsWith('local:')?'本站补充':'原课公开'}}</small><small v-if="isJava && !extra">{{active.tests[item.n-1].startsWith('MoChecks#')?'本站补充':'公开测试'}}</small>
      </li></ul>
      <p v-if="active.interactive">先运行下面的命令，按提示逐个输入你预测的输出。完成后再测试或提交。</p>
      <pre v-if="active.interactive">python3 mograde.py unlock {{active.q}}</pre>
      <pre v-if="!legacy && !manual && !active.archived">python3 mograde.py test {{active.q}}{{suffix}}
python3 mograde.py submit {{active.q}}{{suffix}}</pre>
      <a class="btn" :href="guide">{{manual?'实验说明':'阅读中文题面'}} <ArrowUpRight :size="15"/></a>
    </template>
    <template v-else>
      <h2>连接命令行</h2>
      <p>打开作业目录，在终端运行下方命令，按提示粘贴密钥。密钥仅用于 {{courseName}} 查分和提交，整门课共用，30 天有效。</p>
      <pre>python3 mograde.py login</pre>
      <a v-if="!data?.label" class="primary" :href="login">用 GitHub 登录</a>
      <template v-else>
        <div class="flex">
          <button v-if="!key" class="primary" :disabled="busy" @click="refresh('issue')">{{data.active?'重新生成':'生成密钥'}}</button>
          <button v-if="data.active" class="btn" :disabled="busy" @click="refresh('revoke')">撤销密钥</button>
        </div>
        <div v-if="key" class="secret"><input readonly :aria-label="courseName+' 密钥'" :value="key" @focus="($event.target as HTMLInputElement).select()"/><button @click="copy"><Copy :size="14"/>{{copied?'已复制':'复制'}}</button></div>
        <p>密钥仅显示一次。请勿写入源码或分享给他人。</p>
      </template>
    </template>
    <p v-if="error" role="alert">{{error}}</p>
  </div>
</dialog>
</template>

<style scoped>
.extra-cases small{margin-left:auto;color:var(--muted);white-space:nowrap}
.berkeley .assignments{flex-wrap:wrap;justify-content:flex-start;min-width:0}
.berkeley .tracks{flex-shrink:0;max-width:100%}
.berkeley .course-nav{gap:12px}
.berkeley .assignments a{padding:6px 10px;font-size:14px}
.berkeley h1{flex-wrap:wrap;font-size:clamp(29px,4vw,43px)}
.berkeley .topic code,.berkeley .log,.extra-cases{overflow-wrap:anywhere;white-space:normal}
.berkeley .inline{display:inline;color:var(--ink)}
.berkeley .caption code{display:inline;white-space:nowrap}
.entry{width:100%;text-align:left}
.entry:hover{background:#f5f8ff}
.earlier{margin:14px auto}
.entry code{display:block}
.filter{display:block;font-size:14px;margin-top:12px}
.extra-cases{max-height:38vh;overflow:auto}
.extra-cases b{font:12px var(--mono);flex:none}
@media(max-width:1130px){
  .berkeley .course-nav{align-items:flex-start;flex-direction:column}
  .berkeley .assignments{display:grid;grid-template-columns:repeat(auto-fit,minmax(56px,1fr));width:100%}
  .berkeley .assignments a{padding:5px;text-align:center}
}
@media(max-width:420px){
  .berkeley .tracks a{padding-inline:8px;font-size:13px}
}
.systems .assignments{display:grid;grid-template-columns:repeat(9,auto);width:100%;justify-content:space-between;gap:4px}
.systems .assignments a{white-space:nowrap;flex-direction:column;padding:6px;font-size:13px;gap:2px}
.systems .assignments small{font-size:11px;font-variant-numeric:tabular-nums}
.systems .topic code{white-space:normal;overflow-wrap:anywhere}
@media(max-width:980px){
  .systems .assignments{grid-template-columns:repeat(3,minmax(0,1fr))}
}
@media(max-width:540px){
  .systems .assignments a{white-space:normal;flex-direction:column;font-size:12px;padding:5px 0;gap:1px}
  .systems .assignments small{font-size:10px}
}
@media(max-width:720px){
  .manual .student{width:min(42%,164px);bottom:3%}
  .manual .intro p{max-width:54%}
}
.mit .assignments{grid-template-columns:repeat(10,1fr)}
.architecture .assignments{grid-template-columns:repeat(auto-fit,minmax(68px,1fr))}
.architecture .assignments a,.mit .assignments a{align-items:center}
@media(max-width:1130px){
  .architecture .assignments,.mit .assignments{grid-template-columns:repeat(5,minmax(0,1fr))}
  .architecture .assignments:has(> a:nth-child(9):last-child){grid-template-columns:repeat(3,minmax(0,1fr))}
  .architecture .assignments:has(> a:nth-child(3):last-child){grid-template-columns:repeat(3,minmax(0,1fr))}
}
@media(max-width:720px){
  .mit .student,.architecture .student{width:min(38%,155px);bottom:4%}
  .mit .intro p,.architecture .intro p{max-width:61%}
}
</style>
