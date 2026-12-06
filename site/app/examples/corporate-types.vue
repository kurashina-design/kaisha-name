<script setup lang="ts">
// ruleRows is the content of spec/rules.tsv, which every package bundles.
// It is a site helper here; the packages expose only analyze().
import { analyze, ruleRows } from "@kurashina-design/kaisha-name";

const filter = ref("");

const types = computed(() => {
  const byType = new Map<string, string[]>();
  for (const row of ruleRows) {
    byType.set(row.corporateType, [...(byType.get(row.corporateType) ?? []), row.surface]);
  }
  const query = filter.value.trim();
  return [...byType]
    .map(([corporateType, surfaces]) => ({ corporateType, surfaces }))
    .filter((t) => !query || t.corporateType.includes(query) || t.surfaces.some((s) => s.includes(query)));
});

// Site helper: shows these values live next to the demo.
useDemoState({
  shown: computed(() => types.value.length),
  example: analyze("（社福）青葉会"),
});
</script>

<template>
  <div class="space-y-4">
    <UInput
      v-model="filter"
      icon="i-lucide-filter"
      placeholder="医療 / 社 / ㈱"
      class="w-full"
    />
    <div class="overflow-x-auto rounded-lg border border-default">
      <table class="w-full text-sm">
        <tbody class="divide-y divide-default">
          <tr
            v-for="t in types"
            :key="t.corporateType"
          >
            <td class="whitespace-nowrap px-3 py-2 font-medium text-highlighted">
              {{ t.corporateType }}
            </td>
            <td class="px-3 py-2">
              <div class="flex flex-wrap gap-1">
                <UBadge
                  v-for="s in t.surfaces"
                  :key="s"
                  :label="s"
                  color="neutral"
                  variant="subtle"
                />
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
