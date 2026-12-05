import type { InjectionKey, MaybeRefOrGetter } from "vue";

interface DemoContext {
  variables: Ref<Record<string, MaybeRefOrGetter<unknown>>>;
}

const DEMO: InjectionKey<DemoContext> = Symbol("demo");

/** Used by <DemoFrame>: collects the values the demo inside it shows. */
export function provideDemo() {
  const context: DemoContext = { variables: shallowRef({}) };
  provide(DEMO, context);
  return context;
}

/**
 * Site helper: shows these values live next to the demo, as JSON.
 * Outside a <DemoFrame> it does nothing.
 */
export function useDemoState(variables: Record<string, MaybeRefOrGetter<unknown>>) {
  const context = inject(DEMO, null);
  if (context) context.variables.value = { ...context.variables.value, ...variables };
}
