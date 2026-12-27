<script setup lang="ts">
const { t, locale } = useI18n();
const localePath = useLocalePath();

useSeoMeta({
  title: "machi-postal",
  description: () => t("hero.description"),
  ogTitle: "machi-postal",
  ogDescription: () => t("hero.description"),
});

const { version, dataDate, postalCounts } = useRuntimeConfig().public;
const stats = computed(() => [
  { value: postalCounts.codes.toLocaleString(locale.value), label: t("stats.codes") },
  { value: postalCounts.businesses.toLocaleString(locale.value), label: t("stats.businesses") },
  { value: "3", label: t("stats.languages") },
  { value: dataDate, label: t("stats.asOf") },
]);

const features = computed(() =>
  [
    ["certain", "i-lucide-shield-check"],
    ["reasons", "i-lucide-message-circle-question"],
    ["clean", "i-lucide-text-cursor-input"],
    ["original", "i-lucide-landmark"],
    ["input", "i-lucide-languages"],
    ["offline", "i-lucide-wifi-off"],
  ].map(([key, icon]) => ({
    title: t(`features.${key}.title`),
    description: t(`features.${key}.description`),
    icon,
  })),
);

// scripts/site_snippets.py runs these calls and compares the results.
const installs = [
  {
    label: "Node.js",
    slot: "node",
    code: `npm install @kurashina-design/machi-postal

import { autocomplete } from "@kurashina-design/machi-postal";

autocomplete("100-0001");
// { prefecture: "東京都", city: "千代田区", town: "千代田", emptyReason: null }
autocomplete("011-0951");
// { prefecture: "秋田県", city: "秋田市", town: "", emptyReason: "multiple_towns" }`,
  },
  {
    label: "Python",
    slot: "python",
    code: `python3 -m pip install machi-postal

from machi_postal import autocomplete

autocomplete("100-0001")
# AutocompleteAddress(prefecture='東京都', city='千代田区', town='千代田', empty_reason=None)
autocomplete("011-0951")
# AutocompleteAddress(prefecture='秋田県', city='秋田市', town='', empty_reason='multiple_towns')`,
  },
  {
    label: "Java",
    slot: "java",
    code: `<dependency>
  <groupId>jp.kurashina</groupId>
  <artifactId>machi-postal</artifactId>
  <version>${version}</version>
</dependency>

import jp.kurashina.machipostal.Postal;

Postal.autocomplete("100-0001");
// Optional[AutocompleteAddress[prefecture=東京都, city=千代田区, town=千代田, emptyReason=null]]
Postal.autocomplete("011-0951");
// Optional[AutocompleteAddress[prefecture=秋田県, city=秋田市, town=, emptyReason=MULTIPLE_TOWNS]]`,
  },
];

const { data: list } = await useExampleList();
</script>

<template>
  <div>
    <div class="relative overflow-hidden">
      <div
        class="hero-karigane pointer-events-none absolute inset-0 -z-10"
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
        :ui="{ container: 'lg:items-start', title: 'break-keep' }"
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
          <HeroTry />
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
      :title="t('features.title')"
      :features="features"
    />

    <UPageSection
      :title="t('home.examples.title')"
      :description="t('home.examples.description')"
      :links="[{ label: t('home.examples.link'), to: localePath('/examples'), trailingIcon: 'i-lucide-arrow-right' }]"
    >
      <UPageGrid>
        <UPageCard
          v-for="example in list"
          :key="example.path"
          :title="example.title"
          :description="example.description"
          :to="example.path"
          variant="outline"
        />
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
