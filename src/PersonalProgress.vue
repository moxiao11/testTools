<script setup lang="ts">
import { computed, ref, watch } from 'vue'

const props=defineProps<{
  latest?: {id:number,checks:string}
  labels:string[]
  account?:string|null
  busy:boolean
  login:string
}>()
const emit=defineEmits<{save:[checks:boolean[],previous:number]}>()
const saved=computed<boolean[]>(()=>props.latest ? JSON.parse(props.latest.checks) : props.labels.map(()=>false))
const revision=computed(()=>props.latest?.id??0)
const selection=ref<boolean[]>([])
const base=ref(0)
const modified=ref(false)
const conflict=computed(()=>modified.value && base.value!==revision.value)
function reset(){
  selection.value=[...saved.value]
  base.value=revision.value
  modified.value=false
}
watch(()=>props.account,reset,{immediate:true})
watch(revision,()=>{
  if(!modified.value || saved.value.every((v,i)=>v===selection.value[i]))reset()
})
function mark(){
  modified.value=selection.value.some((v,i)=>saved.value[i]!==v)
  if(!modified.value)reset()
}
</script>

<template>
  <section class="panel personal">
    <h2>登记已完成的阶段</h2>
    <p>仅记录你勾选的阶段。可以修改，进度以最近一次保存为准。</p>
    <fieldset :disabled="busy || !account || conflict">
      <label v-for="(label,i) in labels" :key="label" :class="{checked:selection[i]}">
        <input type="checkbox" v-model="selection[i]" @change="mark">{{label}}
      </label>
    </fieldset>
    <div class="flex" v-if="account">
      <button v-if="conflict" class="btn" @click="reset">读取最新记录</button>
      <template v-else>
        <button class="primary" :disabled="busy || !modified" @click="emit('save', [...selection], base)">保存个人进度</button>
        <button v-if="modified" class="btn" :disabled="busy" @click="reset">取消改动</button>
      </template>
      <span role="status">{{conflict?'另一页面已更新记录。':modified?'尚未保存':latest?'已保存':'还没有记录'}}</span>
    </div>
    <a v-else class="primary" :href="login">用 GitHub 登录后登记</a>
  </section>
</template>

<style scoped>
.personal{padding:22px 4.2%}
h2{font-size:18px;margin:0}
p,span{font-size:14px;color:var(--muted);line-height:1.65}
p{margin:6px 0 16px}
fieldset{padding:0;margin:0 0 18px;border:0;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px}
label{margin:0;display:flex;gap:8px;align-items:center;justify-content:center;border:1px solid var(--line);border-radius:10px;padding:14px 6px;cursor:pointer;font-size:15px;font-weight:550}
label.checked{color:var(--ink);border-color:#aec5fc;background:#f1f6ff}
input{width:16px;height:16px;accent-color:var(--ink);margin:0}
fieldset:disabled label{cursor:default}
button:disabled{opacity:.6;cursor:default}
a{width:fit-content}
.flex{flex-wrap:wrap}
@media(max-width:690px){
  fieldset{grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
  label{font-size:13px;gap:5px;padding:11px 2px}
  .personal{padding-block:18px}
}
</style>
