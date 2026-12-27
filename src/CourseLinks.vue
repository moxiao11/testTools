<script setup lang="ts">
import { ChevronDown } from 'lucide-vue-next'
const props=defineProps<{active:string}>()
const options=[
  ['cs61a','CS 61A','/?hw=cs61a-hw01'], ['cs61b','CS 61B','/?hw=cs61b-hw01'],
  ['cs61c','CS 61C','/?hw=cs61c-lab00'], ['csapp','CS:APP','/?hw=csapp-datalab'],
  ['6s081','MIT 6.S081','/?hw=6s081-util'], ['cmu','CMU 10-414/714','/']
].filter(([name])=>name!==props.active)
function go(event:Event){
  const select=event.target as HTMLSelectElement
  const link=options.find(([name])=>name===select.value)
  if(link) location.assign(link[2])
  select.value=''
}
</script>

<template>
  <a v-for="[id,label,link] in options" :key="id" class="btn course-link" :href="link">{{label}}</a>
  <label class="btn switcher">课程<ChevronDown :size="14"/>
    <select @change="go" aria-label="切换课程">
      <option value="" disabled selected>切换课程</option>
      <option v-for="[id,label] in options" :key="id" :value="id">{{label}}</option>
    </select>
  </label>
</template>

<style scoped>
.switcher{display:none;position:relative;align-items:center;gap:3px}
.switcher:focus-within{outline:3px solid #86a9ff;outline-offset:3px}
.switcher select{position:absolute;inset:0;opacity:0;width:100%;cursor:pointer}
.course-link{white-space:nowrap}
@media(max-width:1060px){
  .course-link{display:none}
  .switcher{display:flex;padding:7px 10px}
}
</style>
