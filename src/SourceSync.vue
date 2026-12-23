<script setup lang="ts">
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { Cloud, Download, RefreshCw, ChevronDown } from 'lucide-vue-next'

const props = defineProps<{hw:string, account?:string, login:string}>()
type Version = {id:number,created:number,size:number,revision:string}
type State = {versions:Version[],pin:number|null,expires:number|null}
const api = '/api/source/'+props.hw+'/'
const state = ref<State>()
const selected = computed(()=>state.value?.versions.find(v=>v.id===state.value?.pin) ?? state.value?.versions[0])
const key = ref('')
const message = ref('')
const busy = ref(false)
const panel = ref<HTMLDetailsElement>()
const date = (time:number)=>new Date(time*1000).toLocaleString('zh-CN',{month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit',second:'2-digit'})

async function call<T = {key?:string}>(path:string,body?:object) {
  const response = await fetch(api+path,body ? {
    method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)
  } : {cache:'no-store'})
  const result = await response.json() as T & {error?:string}
  if(!response.ok) throw new Error(result.error || '操作失败')
  return result
}
async function update(action?:'issue'|'revoke'|'select',id?:number|null) {
  if (!props.account || busy.value) return
  if(action==='revoke'&&!confirm('停用本账号的桌面自动上传？已保存的版本和成绩不会改变。'))return
  if(action==='issue'&&state.value?.expires&&!confirm('重新绑定会让当前设备的上传密钥立即失效，继续吗？'))return
  busy.value=true
  message.value=''
  try {
    if(action==='issue'||action==='revoke')key.value=(await call('device',{action})).key||''
    if(action==='select')await call('select',{id})
    state.value=await call<State>('history')
  } catch(e) { message.value=e instanceof Error ? e.message : '请检查网络' }
  finally {busy.value=false}
}
function refresh(){ if(!document.hidden)update() }
let timer:number
onMounted(()=>{
  refresh()
  window.addEventListener('focus',refresh)
  timer=window.setInterval(()=>{if(panel.value?.open) refresh()},15000)
})
onUnmounted(()=>{window.removeEventListener('focus',refresh);window.clearInterval(timer)})
</script>

<template>
  <details class="sync" ref="panel" @toggle="panel?.open ? refresh() : key=''">
    <summary><Cloud :size="17"/> 代码同步
      <span v-if="selected">{{state?.pin?'已选':'最新'}} · {{selected.revision.slice(0,12)}}</span>
      <span v-else>{{account?'查看版本与设备':'用 GitHub 登录后可用'}}</span>
      <ChevronDown :size="15"/>
    </summary>
    <div v-if="!account" class="sync-body">
      <p>绑定电脑后，可以在不同 Google 账号的 Colab 中读取同一份作业。只有你的 GitHub 账号可以管理这些版本。</p>
      <a class="btn" :href="login">用 GitHub 登录</a>
    </div>
    <div v-else class="sync-body">
      <div class="sync-row"><b>@{{account}} · {{hw.toUpperCase()}}</b><button :disabled="busy" @click="update()"><RefreshCw :size="14"/>刷新</button></div>
      <p>保留最近 10 次更新。选择旧版后，Colab 下次拉取时使用该版。本机继续保存新代码后会自动回到最新版。</p>
      <div class="sync-row version" v-for="v in state?.versions" :key="v.id">
        <code>{{v.revision.slice(0,12)}}</code>
        <time>{{date(v.created)}}</time>
        <a :href="api+'download/'+v.id" :download="hw+'.zip'" :aria-label="'下载版本 '+v.revision.slice(0,12)"><Download :size="16"/></a>
        <span v-if="selected?.id===v.id" class="yes">使用中</span>
        <button v-else :disabled="busy" @click="update('select',v.id===state?.versions[0].id?null:v.id)">选用</button>
      </div>
      <p v-if="state&&!selected">还没有上传。请在下方绑定电脑，再保存作业源码。</p>
      <div class="sync-row device">
        <b>{{state?.expires?'已绑定电脑':'绑定电脑'}}</b>
        <button :disabled="busy" @click="update('issue')">{{state?.expires?'重新绑定':'生成设备密钥'}}</button>
        <button v-if="state?.expires" :disabled="busy" @click="update('revoke')">停用</button>
      </div>
      <p>一个账号绑定一台电脑。设备密钥仅供桌面上传，180 天有效。{{state?.expires?'到期时间 '+date(state.expires)+'。':''}}Colab 请用「获取密钥」中的读码与提交密钥。</p>
      <div v-if="key">
        <div class="secret"><input readonly aria-label="设备上传密钥" :value="key" @focus="($event.target as HTMLInputElement).select()"/></div>
        <p>请复制上方一次性显示的密钥。在本机课程目录运行以下命令，按提示粘贴。请勿将设备密钥写入笔记本。</p>
        <pre>python3 sync.py --bind
python3 sync.py --backend mograde --watch</pre>
      </div>
      <p v-if="message" role="alert" class="note">{{message}}</p>
    </div>
  </details>
</template>

<style scoped>
.sync{background:white;border:1px solid var(--line);border-radius:12px;margin:16px 0 0;font-size:14px}
summary,.sync-row{display:flex;align-items:center;gap:10px}
summary{cursor:pointer;padding:13px 18px;font-weight:600;color:var(--ink)}
summary span{color:var(--muted);font-size:13px;font-weight:400;margin-left:auto}
.sync[open] summary svg:last-child{transform:rotate(180deg)}
.sync-body{border-top:1px solid var(--line);padding:15px 18px}
.sync-body p,time{font-size:13px;color:var(--muted);margin:7px 0}
.sync-body button,.sync-body a{color:var(--ink)}
.sync-body>.btn{width:fit-content}
.sync-row b,.version time{margin-right:auto}
.version{padding:5px 0;flex-wrap:wrap}
.version code{color:inherit}
.version button,.version span{justify-content:center;width:55px;text-align:center;font-size:13px}
.device{border-top:1px solid var(--line);margin-top:10px;padding-top:14px}
@media(max-width:520px){summary,.sync-body{padding:12px}.version{gap:5px}.version time{font-size:11px}.version code{font-size:11px}}
</style>
