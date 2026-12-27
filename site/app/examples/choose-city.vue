<script setup lang="ts">
const { t } = useI18n();

const code = ref("004-0000");
const choice = ref<string>();
const { data, error } = useAsyncData("demo-choose-city", () => searchPostal(code.value), { watch: [code] });

const options = computed(() => {
  const reason = data.value?.autocomplete?.emptyReason;
  if (reason !== "multiple_cities" && reason !== "multiple_prefectures") return [];
  return [...new Set(data.value!.lookup.map((entry) => `${entry.prefecture} ${entry.city}`))];
});
watch(options, () => { choice.value = undefined; });

// Site helper: shows these values live next to the demo.
useDemoState({ autocomplete: () => data.value?.autocomplete, options });
</script>

<template>
  <div class="space-y-4">
    <UFormField
      :label="t('demo.code')"
      :help="t('demo.examples.choose-city.help')"
      :error="error ? t('demo.loadError') : undefined"
    >
      <UInput
        v-model="code"
        class="w-full"
        inputmode="numeric"
        autocomplete="off"
      />
    </UFormField>
    <URadioGroup
      v-if="options.length"
      v-model="choice"
      :legend="t('demo.examples.choose-city.choose')"
      :items="options"
    />
    <p
      v-else
      class="text-sm text-muted"
    >
      {{ t('demo.examples.choose-city.nothing') }}
    </p>
  </div>
</template>
