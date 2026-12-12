const API_URL = "http://127.0.0.1:5001";
const RESULT_STEP = 3;

const form = document.getElementById("prediction-form");
const steps = [...form.querySelectorAll(".step"), document.getElementById("result")];
const stepperList = document.querySelector(".stepper ol");
const stepperButtons = [...document.querySelectorAll(".stepper-step")];
const submitButton = document.getElementById("submit-button");
const errorMessage = document.getElementById("error-message");
const apiStatus = document.getElementById("api-status");
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

const state = {
  current: 0,
  furthest: 0,
  hasResult: false,
  isAnimating: false,
};

// Navegação entre etapas

function updateStepper() {
  stepperList.style.setProperty("--progress", state.current / (steps.length - 1));

  stepperButtons.forEach((button, index) => {
    const reachable = index === RESULT_STEP ? state.hasResult : index <= state.furthest;
    button.disabled = !reachable;
    button.classList.toggle("is-complete", index < state.current);
    if (index === state.current) {
      button.setAttribute("aria-current", "step");
    } else {
      button.removeAttribute("aria-current");
    }
  });
}

function focusStep(step) {
  step.querySelector("legend, h2").focus({ preventScroll: true });
  document.querySelector(".stepper").scrollIntoView({
    behavior: reducedMotion.matches ? "auto" : "smooth",
    block: "nearest",
  });
}

function playAnimation(element, className) {
  if (reducedMotion.matches) {
    return Promise.resolve();
  }
  return new Promise((resolve) => {
    element.addEventListener("animationend", () => {
      element.classList.remove(className);
      resolve();
    }, { once: true });
    element.classList.add(className);
  });
}

async function goToStep(target) {
  if (target === state.current || state.isAnimating) {
    return;
  }

  const direction = target > state.current ? "forward" : "backward";
  const leaving = steps[state.current];
  const entering = steps[target];

  state.current = target;
  state.furthest = Math.max(state.furthest, Math.min(target, RESULT_STEP - 1));
  state.isAnimating = true;
  updateStepper();

  entering.inert = false;
  await Promise.all([
    playAnimation(leaving, `is-leaving-${direction}`),
    playAnimation(entering, `is-entering-${direction}`),
  ]);
  leaving.inert = true;
  focusStep(entering);

  state.isAnimating = false;
}

function goForwardTo(target) {
  if (validateStep(steps[state.current])) {
    goToStep(target);
  }
}

// Validação dos campos

function formatNumber(value) {
  return Number(value).toLocaleString("pt-BR");
}

function validationMessage(field) {
  const { validity } = field;
  if (validity.valueMissing) {
    return field.tagName === "SELECT" ? "Selecione uma opção." : "Preencha este campo.";
  }
  if (validity.badInput) {
    return "Informe um número válido.";
  }
  if (validity.rangeUnderflow || validity.rangeOverflow) {
    return `Informe um valor entre ${formatNumber(field.min)} e ${formatNumber(field.max)}.`;
  }
  if (validity.stepMismatch) {
    return "Informe um número inteiro.";
  }
  return "";
}

function showFieldError(field, message) {
  const container = field.closest(".field");
  const errorId = `${field.id}-error`;
  let error = document.getElementById(errorId);

  if (!error) {
    error = document.createElement("p");
    error.id = errorId;
    error.className = "field-error";
    container.append(error);
  }

  error.textContent = message;
  container.classList.add("is-invalid");
  field.setAttribute("aria-invalid", "true");
  field.setAttribute("aria-describedby", errorId);
}

function clearFieldError(field) {
  field.closest(".field").classList.remove("is-invalid");
  field.removeAttribute("aria-invalid");
  field.removeAttribute("aria-describedby");
  document.getElementById(`${field.id}-error`)?.remove();
}

function validateStep(step) {
  const fields = [...step.querySelectorAll("input, select")];
  let firstInvalid = null;

  fields.forEach((field) => {
    const message = validationMessage(field);
    if (message) {
      showFieldError(field, message);
      firstInvalid ??= field;
    } else {
      clearFieldError(field);
    }
  });

  firstInvalid?.focus();
  return !firstInvalid;
}

// Comunicação com a API

function buildPayload() {
  const payload = {};
  for (const [name, value] of new FormData(form)) {
    const number = Number(value);
    payload[name] = value !== "" && !Number.isNaN(number) ? number : value;
  }
  return payload;
}

function setApiStatus(online, text) {
  apiStatus.textContent = text;
  apiStatus.classList.toggle("is-online", online);
  apiStatus.classList.toggle("is-offline", !online);
}

async function checkApi() {
  try {
    const response = await fetch(`${API_URL}/health`);
    const health = await response.json();
    setApiStatus(true, `API conectada (modelo ${health.model})`);
  } catch {
    setApiStatus(false, "API indisponível. Inicie a API para obter a estimativa.");
    return;
  }
  // Se as faixas não puderem ser lidas, o formulário mantém as definidas no HTML
  applyFieldLimits().catch(() => {});
}

async function applyFieldLimits() {
  const response = await fetch(`${API_URL}/options`);
  const { fields } = await response.json();
  fields
    .filter((field) => field.type === "number")
    .forEach((field) => {
      const input = form.elements[field.name];
      if (input?.tagName === "INPUT") {
        input.min = field.min;
        input.max = field.max;
      }
    });
}

function showApiErrors(errors) {
  const stepIndexes = errors
    .map((error) => form.elements[error.field])
    .filter(Boolean)
    .map((field) => {
      showFieldError(field, "Valor não aceito. Revise este campo.");
      return steps.indexOf(field.closest(".step"));
    });

  if (stepIndexes.length) {
    goToStep(Math.min(...stepIndexes));
  } else {
    showError("Os dados enviados não foram aceitos. Revise as respostas e tente novamente.");
  }
}

function showError(message) {
  errorMessage.textContent = message;
  errorMessage.hidden = false;
}

function showResult(prediction, payload) {
  document.getElementById("result-label").textContent = prediction.label_pt;
  document.getElementById("result-confidence").textContent =
    `Confiança do modelo: ${Math.round(prediction.confidence * 100)}%`;

  const bmi = payload.weight / payload.height ** 2;
  document.getElementById("result-bmi").textContent =
    `IMC calculado com os dados informados: ${bmi.toLocaleString("pt-BR", { maximumFractionDigits: 1 })} kg/m²`;

  document.querySelectorAll(".scale li").forEach((level) => {
    if (level.dataset.label === prediction.label) {
      level.setAttribute("aria-current", "true");
    } else {
      level.removeAttribute("aria-current");
    }
  });

  state.hasResult = true;
  goToStep(RESULT_STEP);
}

async function requestPrediction() {
  errorMessage.hidden = true;
  submitButton.disabled = true;
  submitButton.textContent = "Calculando…";

  const payload = buildPayload();
  try {
    const response = await fetch(`${API_URL}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const body = await response.json();
    if (apiStatus.classList.contains("is-offline")) {
      checkApi();
    }

    if (response.ok) {
      showResult(body, payload);
    } else if (response.status === 422) {
      showApiErrors(body.errors ?? []);
    } else {
      showError("A API não conseguiu calcular a estimativa. Tente novamente em instantes.");
    }
  } catch {
    setApiStatus(false, "API indisponível. Inicie a API para obter a estimativa.");
    showError("Não foi possível conectar à API. Verifique se ela está em execução e tente novamente.");
  } finally {
    submitButton.disabled = false;
    submitButton.textContent = "Estimar nível de obesidade";
  }
}

// Eventos

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const lastFormStep = RESULT_STEP - 1;

  if (state.current < lastFormStep) {
    goForwardTo(state.current + 1);
  } else if (validateStep(steps[lastFormStep])) {
    requestPrediction();
  }
});

form.addEventListener("input", (event) => {
  clearFieldError(event.target);
  if (state.hasResult) {
    state.hasResult = false;
    updateStepper();
  }
});

document.addEventListener("click", (event) => {
  const action = event.target.closest("[data-action]")?.dataset.action;

  if (action === "next") {
    goForwardTo(state.current + 1);
  } else if (action === "back") {
    goToStep(state.current - 1);
  } else if (action === "edit") {
    goToStep(0);
  } else if (action === "restart") {
    form.reset();
    form.querySelectorAll("input, select").forEach(clearFieldError);
    state.furthest = 0;
    state.hasResult = false;
    goToStep(0);
  }
});

stepperButtons.forEach((button, index) => {
  button.addEventListener("click", () => {
    if (index > state.current && state.current < RESULT_STEP) {
      goForwardTo(index);
    } else {
      goToStep(index);
    }
  });
});

updateStepper();
checkApi();
