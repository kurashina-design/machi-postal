<script setup lang="ts">
const { t } = useI18n();

const input = ref("100-0001");
const samples = ["100-0001", "011-0951", "004-0000", "498-0000", "060-0000", "060-8621"];
const { data, error } = useAsyncData("hero", () => searchPostal(input.value), { watch: [input] });

const note = computed(() => {
  if (!input.value.trim()) return t("hero.enter");
  if (!data.value?.autocomplete) return t("hero.notFound");
  return t(`reasons.${data.value.autocomplete.emptyReason ?? "filled"}`);
});
</script>

<template>
  <div class="space-y-4">
    <UFormField :label="t('hero.demoTitle')">
      <UInput
        v-model="input"
        size="xl"
        class="w-full"
        inputmode="numeric"
        autocomplete="off"
        placeholder="100-0001"
        :ui="{ base: 'font-mono' }"
      />
    </UFormField>

    <div
      class="flex flex-wrap gap-1.5"
      role="group"
      :aria-label="t('hero.samples')"
    >
      <UButton
        v-for="sample in samples"
        :key="sample"
        :label="sample"
        size="xs"
        color="neutral"
        :variant="sample === input ? 'solid' : 'subtle'"
        :aria-pressed="sample === input"
        class="font-mono"
        @click="input = sample"
      />
    </div>

    <p
      v-if="error"
      class="text-sm text-error"
      role="alert"
    >
      {{ t('demo.loadError') }}
    </p>
    <template v-else>
      <p
        class="min-h-10 text-sm text-toned"
        aria-live="polite"
      >
        {{ note }}
      </p>
      <DemoVariable
        name="autocomplete(code)"
        :value="data?.autocomplete"
      />
      <DemoVariable
        name="lookup(code)"
        :value="data?.lookup"
      />
    </template>
  </div>
</template>
