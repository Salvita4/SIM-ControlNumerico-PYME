import { createApp } from "vue";
import { IonicVue } from "@ionic/vue";

import "@ionic/vue/css/core.css";
import "@ionic/vue/css/normalize.css";
import "@ionic/vue/css/structure.css";
import "@ionic/vue/css/typography.css";
import "@ionic/vue/css/padding.css";
import "@ionic/vue/css/flex-utils.css";

import App from "./App.vue";
import "./theme/variables.css";
import "./styles.css";

createApp(App).use(IonicVue).mount("#app");
