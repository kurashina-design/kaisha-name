<script setup lang="ts">
// Site helper: one live value of a demo, as JSON. It lights up when it changes.
const props = defineProps<{ name: string, value: unknown }>();

const text = computed(() => formatJson(props.value));
const changes = ref(0);
watch(text, () => changes.value++);
</script>

<template>
  <div class="text-xs">
    <code class="mb-1 block font-semibold text-highlighted">{{ name }}</code>
    <pre
      :key="changes"
      class="max-h-72 overflow-auto rounded-md bg-elevated/60 px-3 py-2 font-mono leading-5"
      :class="{ 'demo-changed': changes > 0 }"
    >{{ text }}</pre>
  </div>
</template>
