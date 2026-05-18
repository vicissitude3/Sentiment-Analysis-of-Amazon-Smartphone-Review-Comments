<script setup>
import { computed } from "vue";

const props = defineProps({
  sentiment: {
    type: String,
    required: true,
  },
});

const normalized = computed(() => props.sentiment.toLowerCase());
</script>

<template>
  <span class="sentiment-pill" :class="normalized">
    {{ sentiment }}
  </span>
</template>
