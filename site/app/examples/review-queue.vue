<script setup lang="ts">
import { analyze, type Result } from "@kurashina-design/kaisha-name";

const names = ref([
  "株式会社 青葉商事",
  "青葉（株）商事",
  "（株）青葉（同）",
  "青葉ホールディングス",
  "（有）若葉",
  "株式会社",
  "小林建設株式会社介護サポート九州",
]);
const newName = ref("");

// Accept a result automatically only when an entity type was found at one end,
// a name remains, and nothing follows the trade name. Everything else goes to a person.
function needsReview(result: Result) {
  return result.position === "none" || result.position === "ambiguous" || result.baseName === ""
    || result.trailing !== null;
}

const results = computed(() => names.value.map((name) => analyze(name)));
const accepted = computed(() => results.value.filter((r) => !needsReview(r)));
const review = computed(() => results.value.filter((r) => needsReview(r)));

function add() {
  if (newName.value.trim()) names.value = [...names.value, newName.value];
  newName.value = "";
}

// Site helper: shows these values live next to the demo.
useDemoState({
  accepted: computed(() => accepted.value.map((r) => r.normalized)),
  review: computed(() => review.value.map((r) => ({ original: r.original, position: r.position, trailing: r.trailing }))),
});
</script>

<template>
  <div class="space-y-4">
    <form
      class="flex gap-2"
      @submit.prevent="add"
    >
      <UInput
        v-model="newName"
        placeholder="青葉（医）"
        class="flex-1"
      />
      <UButton
        type="submit"
        icon="i-lucide-plus"
        label="Add"
      />
    </form>
    <div class="grid gap-3 sm:grid-cols-2">
      <UCard variant="subtle">
        <p class="mb-2 flex items-center gap-1.5 text-sm font-medium text-highlighted">
          <UIcon
            name="i-lucide-circle-check"
            class="size-4 text-success"
          />
          Accepted
        </p>
        <ul class="space-y-1 text-sm">
          <li
            v-for="r in accepted"
            :key="r.original"
          >
            {{ r.normalized }}
          </li>
        </ul>
      </UCard>
      <UCard variant="subtle">
        <p class="mb-2 flex items-center gap-1.5 text-sm font-medium text-highlighted">
          <UIcon
            name="i-lucide-user-search"
            class="size-4 text-warning"
          />
          Needs review
        </p>
        <ul class="space-y-1 text-sm">
          <li
            v-for="r in review"
            :key="r.original"
            class="flex items-center justify-between gap-2"
          >
            <span>{{ r.original }}</span>
            <code class="text-xs text-muted">{{ r.trailing !== null ? `trailing: ${r.trailing}` : r.position }}</code>
          </li>
        </ul>
      </UCard>
    </div>
  </div>
</template>
