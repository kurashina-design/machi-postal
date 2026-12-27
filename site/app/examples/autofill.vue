<script setup lang="ts">
const { t } = useI18n();

const code = ref("100-0001");
const names = ["prefecture", "city", "town"] as const;
const form = reactive({ prefecture: "", city: "", town: "" });
const filled = { ...form };
const { data, error } = useAsyncData("demo-autofill", () => searchPostal(code.value), { watch: [code] });

// An empty result clears only what the last search filled in, never what the user typed.
watch(data, (result) => {
  const address = result?.autocomplete;
  if (!address) return;
  for (const name of names) {
    if (address[name] || form[name] === filled[name]) form[name] = address[name];
    filled[name] = address[name];
  }
}, { immediate: true });

// Site helper: shows these values live next to the demo.
useDemoState({ autocomplete: () => data.value?.autocomplete });
</script>

<template>
  <div class="space-y-4">
    <UFormField
      :label="t('demo.code')"
      :help="t('demo.examples.autofill.help')"
      :error="error ? t('demo.loadError') : undefined"
    >
      <UInput
        v-model="code"
        class="w-full"
        inputmode="numeric"
        autocomplete="off"
      />
    </UFormField>
    <UFormField
      v-for="name in names"
      :key="name"
      :label="t(`demo.${name}`)"
    >
      <UInput
        v-model="form[name]"
        class="w-full"
        autocomplete="off"
      />
    </UFormField>
  </div>
</template>
