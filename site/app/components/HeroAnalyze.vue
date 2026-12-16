<script setup lang="ts">
import { analyze } from "@kurashina-design/kaisha-name";

const { t } = useI18n();
const query = ref("（株） 青葉商事");
const result = computed(() => analyze(query.value));

const samples = ["（株） 青葉商事", "青葉商事(株）", "㈱青葉", "(一社)青葉協会", "小林建設株式会社介護サポート九州", "株式会社小林 アーネスト建設 介護サポート九州", "（株）青葉（同）"];

const positionColor = computed(() => ({
  prefix: "primary",
  suffix: "primary",
  middle: "primary",
  none: "neutral",
  ambiguous: "warning",
} as const)[result.value.position]);
</script>

<template>
  <div class="space-y-4">
    <div class="flex items-center gap-2 text-sm font-medium text-highlighted">
      <UIcon
        name="i-lucide-wand-sparkles"
        class="size-4 text-primary"
      />
      {{ t('hero.demoTitle') }}
    </div>
    <UInput
      v-model="query"
      :placeholder="t('hero.demoPlaceholder')"
      icon="i-lucide-building-2"
      size="xl"
      class="w-full"
      :aria-label="t('hero.demoPlaceholder')"
    />
    <div class="flex flex-wrap gap-1.5">
      <UButton
        v-for="sample in samples"
        :key="sample"
        :label="sample"
        size="xs"
        color="neutral"
        :variant="sample === query ? 'solid' : 'subtle'"
        @click="query = sample"
      />
    </div>

    <dl
      class="divide-y divide-default rounded-lg border border-default text-sm"
      aria-live="polite"
    >
      <div class="flex items-center justify-between gap-3 px-3 py-2.5">
        <dt class="font-mono text-xs text-muted">
          normalized
        </dt>
        <dd class="min-w-0 truncate text-base font-semibold text-highlighted">
          {{ result.normalized || '""' }}
        </dd>
      </div>
      <div class="flex items-center justify-between gap-3 px-3 py-2.5">
        <dt class="font-mono text-xs text-muted">
          corporateType
        </dt>
        <dd class="min-w-0 truncate">
          {{ result.corporateType ?? 'null' }}
        </dd>
      </div>
      <div class="flex items-center justify-between gap-3 px-3 py-2.5">
        <dt class="font-mono text-xs text-muted">
          baseName
        </dt>
        <dd class="min-w-0 truncate">
          {{ result.baseName || '""' }}
        </dd>
      </div>
      <div class="flex items-center justify-between gap-3 px-3 py-2.5">
        <dt class="font-mono text-xs text-muted">
          trailing
        </dt>
        <dd class="min-w-0 truncate">
          {{ result.trailing ?? 'null' }}
        </dd>
      </div>
      <div class="flex items-center justify-between gap-3 px-3 py-2.5">
        <dt class="font-mono text-xs text-muted">
          position
        </dt>
        <dd>
          <UBadge
            :label="result.position"
            :color="positionColor"
            variant="subtle"
            class="font-mono"
          />
        </dd>
      </div>
    </dl>
    <p class="text-xs text-dimmed">
      {{ t(`hero.positionHint.${result.position}`) }}
      <template v-if="result.trailing !== null">
        {{ t('hero.trailingHint') }}
      </template>
    </p>
  </div>
</template>
