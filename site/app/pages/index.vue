<script setup lang="ts">
import { ruleRows, surfaceCount } from "@kurashina-design/kaisha-name";
import cases from "../../../tests/cases.json";
import registeredText from "../../../spec/registered.tsv?raw";

const { t } = useI18n();
const localePath = useLocalePath();

useSeoMeta({
  title: "kaisha-name",
  description: () => t("hero.description"),
  ogTitle: "kaisha-name",
  ogDescription: () => t("hero.description"),
});

const typeCount = new Set(ruleRows.map((row) => row.corporateType)).size;
const registeredCount = registeredText.split("\n").filter(Boolean).length;

const stats = computed(() => [
  { value: String(typeCount), label: t("stats.types") },
  { value: String(surfaceCount), label: t("stats.surfaces") },
  { value: "3", label: t("stats.languages") },
  { value: String(cases.length), label: t("stats.cases") },
]);

const features = computed(() =>
  [
    ["position", "i-lucide-arrow-left-right"],
    ["abbreviations", "i-lucide-parentheses"],
    ["longest", "i-lucide-ruler"],
    ["ambiguity", "i-lucide-split"],
    ["body", "i-lucide-lock"],
    ["languages", "i-lucide-code-xml"],
  ].map(([key, icon]) => ({
    title: t(`features.${key}.title`),
    description: t(`features.${key}.description`),
    icon,
  })),
);

const registries = [
  { label: "npm", to: "https://www.npmjs.com/package/@kurashina-design/kaisha-name" },
  { label: "PyPI", to: "https://pypi.org/project/kaisha-name/" },
  { label: "Maven Central", to: "https://central.sonatype.com/artifact/jp.kurashina/kaisha-name" },
];

const installs = [
  {
    label: "Node.js",
    slot: "node",
    code: `npm install @kurashina-design/kaisha-name

import { analyze } from "@kurashina-design/kaisha-name";
analyze("（株） 青葉商事").normalized; // "株式会社青葉商事"`,
  },
  {
    label: "Python",
    slot: "python",
    code: `pip install kaisha-name

from kaisha_name import analyze
analyze("（株） 青葉商事").normalized  # "株式会社青葉商事"`,
  },
  {
    label: "Java",
    slot: "java",
    code: `<dependency>
  <groupId>jp.kurashina</groupId>
  <artifactId>kaisha-name</artifactId>
  <version><!-- latest --></version>
</dependency>

KaishaName.analyze("（株） 青葉商事").getNormalized(); // "株式会社青葉商事"`,
  },
];

const { data: list } = await useExampleList();
const categories = computed(() => exampleCategories
  .map((category) => ({
    category,
    count: (list.value ?? []).filter((e) => e.category === category).length,
  }))
  .filter((c) => c.count));

const categoryIcons: Record<string, string> = {
  cleanup: "i-lucide-sheet",
  reference: "i-lucide-book-open",
};
</script>

<template>
  <div>
    <div class="relative overflow-hidden">
      <div
        class="hero-shippo pointer-events-none absolute inset-0 -z-10"
        aria-hidden="true"
      />
      <UPageHero
        :title="t('hero.title')"
        :description="t('hero.description')"
        :links="[
          { label: t('hero.examples'), to: localePath('/examples'), trailingIcon: 'i-lucide-arrow-right', size: 'xl' },
          { label: t('hero.start'), to: localePath('/docs/getting-started'), color: 'neutral', variant: 'subtle', size: 'xl' },
        ]"
        orientation="horizontal"
      >
        <template #headline>
          <UBadge
            :label="t('hero.badge')"
            variant="subtle"
          />
        </template>
        <UCard
          variant="outline"
          class="bg-default/80 backdrop-blur"
        >
          <HeroAnalyze />
        </UCard>
      </UPageHero>
    </div>

    <UContainer>
      <dl class="grid grid-cols-2 gap-px overflow-hidden rounded-xl border border-default bg-(--ui-border) sm:grid-cols-4">
        <div
          v-for="stat in stats"
          :key="stat.label"
          class="bg-default px-5 py-6 text-center"
        >
          <dt class="text-sm text-muted">
            {{ stat.label }}
          </dt>
          <dd class="mt-1 text-2xl font-semibold tabular-nums text-highlighted sm:text-3xl">
            {{ stat.value }}
          </dd>
        </div>
      </dl>
    </UContainer>

    <UPageSection
      :title="t('data.title')"
      :description="t('data.description')"
      :links="[{ label: t('data.rules'), to: localePath('/docs/rules'), trailingIcon: 'i-lucide-arrow-right' }]"
    >
      <UPageGrid class="lg:grid-cols-2">
        <UPageCard
          icon="i-lucide-scale"
          :title="t('data.law.title')"
          :description="t('data.law.description', { types: typeCount })"
          variant="outline"
        />
        <UPageCard
          icon="i-lucide-database"
          :title="t('data.registry.title')"
          :description="t('data.registry.description', { count: registeredCount.toLocaleString('en-US') })"
          variant="outline"
        />
      </UPageGrid>
      <p class="text-center text-xs text-muted">
        <a
          href="https://www.houjin-bangou.nta.go.jp/"
          target="_blank"
          rel="noopener"
          class="hover:underline"
        >{{ t('data.source') }}</a>
      </p>
    </UPageSection>

    <UPageSection
      :title="t('features.title')"
      :features="features"
    />

    <UPageSection
      :title="t('home.examples.title')"
      :description="t('home.examples.description')"
      :links="[{ label: t('home.examples.link'), to: localePath('/examples'), trailingIcon: 'i-lucide-arrow-right' }]"
    >
      <UPageGrid class="lg:grid-cols-2">
        <UPageCard
          v-for="c in categories"
          :key="c.category"
          :icon="categoryIcons[c.category]"
          :title="t(`examples.categories.${c.category}`)"
          :description="t(`examples.categoryDescriptions.${c.category}`)"
          :to="`${localePath('/examples')}#${c.category}`"
          variant="outline"
        >
          <template #footer>
            <span class="text-sm text-muted">{{ t('home.examples.count', { count: c.count }) }}</span>
          </template>
        </UPageCard>
      </UPageGrid>
    </UPageSection>

    <UPageSection :title="t('install.title')">
      <UTabs
        :items="installs"
        class="mx-auto w-full max-w-3xl"
      >
        <template
          v-for="item in installs"
          :key="item.slot"
          #[item.slot]
        >
          <pre class="overflow-x-auto rounded-md bg-elevated p-4 text-sm"><code>{{ item.code }}</code></pre>
        </template>
      </UTabs>
      <p class="mx-auto mt-3 flex max-w-3xl flex-wrap items-center justify-center gap-x-3 gap-y-1 text-sm text-muted">
        <span>{{ t('install.registries') }}</span>
        <ULink
          v-for="r in registries"
          :key="r.label"
          :to="r.to"
          target="_blank"
          class="text-primary hover:underline"
        >
          {{ r.label }}
        </ULink>
      </p>
    </UPageSection>

    <UPageSection
      :title="t('brand.title')"
      :description="t('brand.description')"
    >
      <template #headline>
        <div class="mb-2 flex justify-center">
          <BrandLogo class="h-8 sm:h-10" />
        </div>
      </template>
      <template #links>
        <UButton
          :label="t('brand.link')"
          to="https://github.com/kurashina-design"
          target="_blank"
          icon="i-simple-icons-github"
          color="neutral"
          variant="outline"
        />
      </template>
    </UPageSection>
  </div>
</template>
