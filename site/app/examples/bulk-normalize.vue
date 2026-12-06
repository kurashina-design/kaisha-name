<script setup lang="ts">
import { analyze } from "@kurashina-design/kaisha-name";

// One company name per line, as pasted from a CSV column.
const input = ref([
  "（株） 青葉商事",
  "青葉商事(株）",
  "㈲ 若葉工務店",
  "(一社)青葉協会",
  "医療法人社団　青葉会",
  "小林建設株式会社 介護サポート九州",
  "（株）青葉（同）",
].join("\n"));

const rows = computed(() => input.value
  .split("\n")
  .filter((line) => line.trim() !== "")
  .map((line) => analyze(line)));

// Site helper: shows these values live next to the demo.
useDemoState({ "rows[0]": computed(() => rows.value[0] ?? null) });
</script>

<template>
  <div class="space-y-4">
    <UTextarea
      v-model="input"
      :rows="7"
      autoresize
      class="w-full font-mono"
    />
    <div class="overflow-x-auto rounded-lg border border-default">
      <table class="w-full text-sm">
        <thead class="bg-elevated/60 text-left text-xs text-muted">
          <tr>
            <th class="px-3 py-2 font-mono">
              normalized
            </th>
            <th class="px-3 py-2 font-mono">
              corporateType
            </th>
            <th class="px-3 py-2 font-mono">
              trailing
            </th>
            <th class="px-3 py-2 font-mono">
              position
            </th>
          </tr>
        </thead>
        <tbody class="divide-y divide-default">
          <tr
            v-for="(row, index) in rows"
            :key="index"
          >
            <td class="px-3 py-2 text-highlighted">
              {{ row.normalized }}
            </td>
            <td class="px-3 py-2">
              {{ row.corporateType ?? "—" }}
            </td>
            <td class="px-3 py-2">
              {{ row.trailing ?? "—" }}
            </td>
            <td class="px-3 py-2">
              <UBadge
                :label="row.position"
                :color="row.position === 'ambiguous' ? 'warning' : row.position === 'none' ? 'neutral' : 'primary'"
                variant="subtle"
                class="font-mono"
              />
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
