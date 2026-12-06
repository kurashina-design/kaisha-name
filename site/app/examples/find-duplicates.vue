<script setup lang="ts">
import { analyze } from "@kurashina-design/kaisha-name";

// Customer records typed by different people.
const customers = [
  { id: 101, name: "（株） 青葉商事" },
  { id: 102, name: "株式会社青葉商事" },
  { id: 103, name: "㈱青葉商事" },
  { id: 104, name: "青葉商事(株)" },
  { id: 105, name: "青葉商事株式会社" },
  { id: 106, name: "(同) 若葉企画" },
  { id: 107, name: "合同会社若葉企画" },
  { id: 108, name: "若葉企画" },
];

// Group by the normalized name. 前株 and 後株 stay apart: they are different registered names.
const groups = computed(() => {
  const byName = new Map<string, typeof customers>();
  for (const customer of customers) {
    const key = analyze(customer.name).normalized;
    byName.set(key, [...(byName.get(key) ?? []), customer]);
  }
  return [...byName].map(([normalized, records]) => ({ normalized, records }));
});

// Site helper: shows these values live next to the demo.
useDemoState({
  duplicates: computed(() => groups.value
    .filter((group) => group.records.length > 1)
    .map((group) => ({ normalized: group.normalized, ids: group.records.map((r) => r.id) }))),
});
</script>

<template>
  <div class="space-y-3">
    <div
      v-for="group in groups"
      :key="group.normalized"
      class="rounded-lg border border-default p-3"
      :class="group.records.length > 1 && 'border-primary/60 bg-primary/5'"
    >
      <p class="mb-2 flex items-center gap-2 font-semibold text-highlighted">
        {{ group.normalized }}
        <UBadge
          v-if="group.records.length > 1"
          :label="`× ${group.records.length}`"
          variant="subtle"
        />
      </p>
      <div class="flex flex-wrap gap-1.5">
        <UBadge
          v-for="record in group.records"
          :key="record.id"
          :label="`#${record.id} ${record.name}`"
          color="neutral"
          variant="outline"
        />
      </div>
    </div>
  </div>
</template>
