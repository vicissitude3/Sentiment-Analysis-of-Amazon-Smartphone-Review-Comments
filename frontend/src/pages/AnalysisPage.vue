<script setup>
import { computed, reactive, ref, watch } from "vue";

import { analyzeText } from "../api/analyze";
import AppShell from "../components/AppShell.vue";
import AspectGrid from "../components/AspectGrid.vue";
import SentimentPill from "../components/SentimentPill.vue";
import StatMetric from "../components/StatMetric.vue";

const form = reactive({
  text: "",
  model_type: "english_sgd",
  include_translation: false,
});

const submitting = ref(false);
const errorMessage = ref("");
const result = ref(null);

const modelOptions = [
  {
    value: "english_sgd",
    label: "English SGDClassifier",
    hint: "Use for English reviews and show the English training figures.",
    placeholder: "Example: The battery lasts all day but the camera feels weak in low light.",
  },
  {
    value: "chinese_sgd",
    label: "中文情感模型",
    hint: "用于中文评论分析，并展示中文模型训练图表。",
    placeholder: "示例：续航很强，拍照不错，但是系统偶尔会卡顿。",
  },
];

const selectedModel = computed(
  () => modelOptions.find((item) => item.value === form.model_type) || modelOptions[0],
);

const showTranslationToggle = computed(() => form.model_type === "english_sgd");

const topProbability = computed(() => {
  if (!result.value?.probabilities?.length) {
    return "0.00";
  }
  const best = [...result.value.probabilities].sort((left, right) => right.probability - left.probability)[0];
  return Number(best.probability).toFixed(2);
});

watch(
  () => form.model_type,
  (modelType) => {
    if (modelType !== "english_sgd") {
      form.include_translation = false;
    }
  },
);

async function submitAnalysis() {
  errorMessage.value = "";
  submitting.value = true;

  try {
    result.value = await analyzeText(form);
  } catch (error) {
    errorMessage.value = error.message;
  } finally {
    submitting.value = false;
  }
}
</script>

<template>
  <AppShell>
    <section class="hero-panel panel split-hero">
      <div>
        <p class="eyebrow">Live Inference Console</p>
        <h1>Analyze a single review with an English or Chinese model.</h1>
        <p class="lead">
          The backend now routes single-review inference to either the English SGDClassifier or the
          Chinese sentiment model, then returns overall sentiment, confidence, class probabilities,
          six aspect signals, and training figures for direct comparison.
        </p>
      </div>

      <div class="metric-row">
        <StatMetric label="Selected Model" :value="selectedModel.label" hint="Manual routing for single-review analysis" />
        <StatMetric
          label="Primary Figure"
          value="Precision"
          hint="English and Chinese models both expose direct precision curves"
        />
      </div>
    </section>

    <div class="two-column-grid">
      <section class="panel">
        <div class="section-heading">
          <div>
            <p class="eyebrow">Request Input</p>
            <h2>Review Text</h2>
          </div>
        </div>

        <form class="form-stack" @submit.prevent="submitAnalysis">
          <div class="model-picker">
            <span class="field-label">Model Selection</span>
            <div class="model-option-grid">
              <button
                v-for="option in modelOptions"
                :key="option.value"
                type="button"
                class="model-option"
                :class="{ active: form.model_type === option.value }"
                @click="form.model_type = option.value"
              >
                <strong>{{ option.label }}</strong>
                <span>{{ option.hint }}</span>
              </button>
            </div>
          </div>

          <label>
            Review text
            <textarea
              v-model.trim="form.text"
              rows="10"
              minlength="3"
              maxlength="5000"
              :placeholder="selectedModel.placeholder"
              required
            />
          </label>

          <label v-if="showTranslationToggle" class="checkbox-row">
            <input v-model="form.include_translation" type="checkbox" />
            <span>Return Chinese translation for English reviews when the backend key is available.</span>
          </label>

          <button class="primary-button" type="submit" :disabled="submitting">
            {{ submitting ? "Analyzing..." : "Run Analysis" }}
          </button>
        </form>

        <p v-if="errorMessage" class="form-error">{{ errorMessage }}</p>
      </section>

      <section class="panel">
        <div class="section-heading">
          <div>
            <p class="eyebrow">Response Summary</p>
            <h2>Inference Result</h2>
          </div>
        </div>

        <div v-if="result" class="result-stack">
          <div class="result-header">
            <SentimentPill :sentiment="result.overall_sentiment" />
            <span class="inline-chip">Top probability {{ topProbability }}</span>
          </div>

          <div class="metric-row">
            <StatMetric label="Model" :value="result.model_name" />
            <StatMetric label="Overall sentiment" :value="result.overall_sentiment" />
            <StatMetric label="Confidence" :value="Number(result.confidence).toFixed(2)" />
            <StatMetric label="Cleaned text size" :value="result.cleaned_text.length" />
          </div>

          <div class="probability-list">
            <article v-for="item in result.probabilities" :key="item.label" class="probability-card">
              <div class="probability-top">
                <span>{{ item.label }}</span>
                <strong>{{ Number(item.probability).toFixed(2) }}</strong>
              </div>
              <div class="bar-track">
                <div class="bar-fill" :style="{ width: `${item.probability * 100}%` }"></div>
              </div>
            </article>
          </div>

          <article class="content-block">
            <h3>Cleaned text</h3>
            <p>{{ result.cleaned_text }}</p>
          </article>

          <article v-if="result.translation" class="content-block">
            <h3>Chinese translation</h3>
            <p>{{ result.translation }}</p>
          </article>

        </div>

        <div v-else class="empty-state">
          Submit a review to populate probabilities, six-dimensional evidence, and model figures.
        </div>
      </section>
    </div>

    <section class="panel">
      <div class="section-heading">
        <div>
          <p class="eyebrow">Aspect Breakdown</p>
          <h2>Six-dimensional review reading</h2>
        </div>
      </div>

      <AspectGrid :aspects="result?.aspects || []" />
    </section>
  </AppShell>
</template>
