<template>
  <svg 
    class="sparkline" 
    viewBox="0 0 100 30" 
    preserveAspectRatio="none"
  >
    <path
      v-if="hasData"
      class="sparkline-path"
      :d="pathData"
      fill="none"
      :stroke="color"
      stroke-width="2"
      stroke-linecap="round"
      stroke-linejoin="round"
      vector-effect="non-scaling-stroke"
    />
    <defs>
      <linearGradient :id="gradientId" x1="0%" y1="0%" x2="0%" y2="100%">
        <stop offset="0%" :stop-color="color" stop-opacity="0.3" />
        <stop offset="100%" :stop-color="color" stop-opacity="0" />
      </linearGradient>
    </defs>
    <path
      v-if="hasData"
      class="sparkline-area"
      :d="areaPathData"
      :fill="`url(#${gradientId})`"
    />
  </svg>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  data: { type: Array, default: () => [] },
  color: { type: String, default: 'var(--primary)' }
})

const gradientId = computed(() => `sparkline-gradient-${Math.random().toString(36).substr(2, 9)}`)

const hasData = computed(() => props.data.some(v => v > 0))

const pathData = computed(() => {
  if (!props.data.length) return ''
  
  const max = Math.max(...props.data, 1)
  const min = Math.min(...props.data)
  const range = max - min || 1
  
  const points = props.data.map((value, index) => {
    const x = (index / (props.data.length - 1)) * 100
    const y = 30 - ((value - min) / range) * 28 - 1
    return `${x},${y}`
  })
  
  return `M ${points.join(' L ')}`
})

const areaPathData = computed(() => {
  if (!props.data.length) return ''
  
  const max = Math.max(...props.data, 1)
  const min = Math.min(...props.data)
  const range = max - min || 1
  
  const points = props.data.map((value, index) => {
    const x = (index / (props.data.length - 1)) * 100
    const y = 30 - ((value - min) / range) * 28 - 1
    return `${x},${y}`
  })
  
  return `M ${points.join(' L ')} L 100,30 L 0,30 Z`
})
</script>

<style scoped>
.sparkline {
  width: 100%;
  height: 100%;
  overflow: visible;
}

.sparkline-path {
  transition: d 200ms ease;
}
</style>
