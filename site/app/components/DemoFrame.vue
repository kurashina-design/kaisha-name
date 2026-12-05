<script setup lang="ts">
// Site helper: renders a demo next to the values the library returned.
defineProps<{ /** Always put the values below the demo. */ stacked?: boolean }>();
const { variables } = provideDemo();
const { t } = useI18n();
</script>

<template>
  <div
    class="grid gap-6"
    :class="!stacked && 'lg:grid-cols-2'"
  >
    <div class="min-w-0">
      <slot />
    </div>
    <div
      v-if="Object.keys(variables).length"
      class="min-w-0 space-y-3"
      aria-live="off"
    >
      <p class="flex items-center gap-1.5 text-xs font-medium text-muted">
        <UIcon
          name="i-lucide-braces"
          class="size-3.5"
        />
        {{ t('demo.state') }}
      </p>
      <DemoVariable
        v-for="(value, name) in variables"
        :key="name"
        :name="String(name)"
        :value="toValue(value)"
      />
    </div>
  </div>
</template>
