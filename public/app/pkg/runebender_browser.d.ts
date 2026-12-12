/* tslint:disable */
/* eslint-disable */

export class BrowserEditor {
    free(): void;
    [Symbol.dispose](): void;
    access_action(id: string, kind: string, anchor: number, focus: number): void;
    /**
     * Advance widget timers and report whether painting or accessibility needs a new frame.
     */
    advance_animation(elapsed_ms: number): boolean;
    feedback(): string;
    focus(focused: boolean): void;
    frame(elapsed_ms: number): Uint8Array;
    /**
     * What became of an "open" or "save" request the page carried out.
     */
    host_result(kind: string, ok: boolean, message: string): void;
    key(down: boolean, key: string, code: string, mods: number, repeat: boolean): void;
    constructor(width: number, height: number, scale: number, use_super: boolean);
    /**
     * Open a UFO or designspace folder the page read: `ufo_name` when the folder is the UFO.
     * Returns an empty string, or the error.
     */
    open_bundle(ufo_name: string | null | undefined, bundle: Uint8Array): string;
    /**
     * Paint a CPU frame into the canvas while its pixels are borrowed from Wasm memory.
     */
    paint_cpu(context: CanvasRenderingContext2D, elapsed_ms: number): void;
    pinch(x: number, y: number, delta: number): void;
    pointer(event: PointerEvent, kind: string, count: number, scale: number): void;
    /**
     * Capture editable sources without acknowledging an explicit save or changing its destination.
     */
    recovery_bundle(): Uint8Array;
    /**
     * Capture changed GLIFs since this document's checkpoint, or request a full replacement.
     */
    recovery_delta(since: number): Uint8Array | undefined;
    /**
     * Current document revision as an exact JavaScript integer, including for a clean document.
     */
    recovery_revision(): number | undefined;
    resize(width: number, height: number, scale: number): void;
    /**
     * Restore the feature buffer and mark a reopened checkpoint as awaiting an explicit save.
     */
    restore_draft(master: number, features?: string | null): void;
    /**
     * The files the page must write to save the font; empty when nothing can be saved.
     */
    save_bundle(into_new_folder: boolean): Uint8Array;
    scroll(x: number, y: number, dx: number, dy: number, mods: number): void;
    /**
     * Build a downloadable ZIP of the editable project, including unchanged files.
     */
    source_zip(): Uint8Array;
    state(): string;
    text(kind: number, text: string): void;
}

/**
 * A canvas surface and its renderer, independently replaceable while editing.
 */
export class GpuPresenter {
    private constructor();
    free(): void;
    [Symbol.dispose](): void;
    /**
     * Request only the named backend, so a successful frame identifies its renderer.
     */
    static open(canvas: HTMLCanvasElement, backend: string, id: number): Promise<GpuPresenter>;
    /**
     * Rasterize the shared scene directly into the current surface texture.
     */
    paint(editor: BrowserEditor, elapsed_ms: number): void;
}

/**
 * Compile and check an immutable source snapshot in the browser's module worker.
 * Returns a `BrowserQaStage` so `export-worker.js` can lazily load `runebender_qa_worker.wasm`
 * only when a Fontspector profile is requested.
 */
export function check_google_fonts(snapshot: Uint8Array): Uint8Array;

/**
 * Compile the immutable font snapshot in a dedicated browser worker.
 */
export function compile_export(snapshot: Uint8Array, operation: string): Uint8Array;

/**
 * Merge findings from the lazy-loaded Fontspector worker back into the QA report,
 * remapping production glyph names to source glyph names.
 */
export function finish_google_fonts_qa(stage_bytes: Uint8Array, findings_bytes?: Uint8Array | null, fontspector_error?: string | null): Uint8Array;

export type InitInput = RequestInfo | URL | Response | BufferSource | WebAssembly.Module;

export interface InitOutput {
    readonly memory: WebAssembly.Memory;
    readonly __wbg_browsereditor_free: (a: number, b: number) => void;
    readonly __wbg_gpupresenter_free: (a: number, b: number) => void;
    readonly browsereditor_access_action: (a: number, b: number, c: number, d: number, e: number, f: number, g: number) => void;
    readonly browsereditor_advance_animation: (a: number, b: number) => number;
    readonly browsereditor_feedback: (a: number) => [number, number];
    readonly browsereditor_focus: (a: number, b: number) => void;
    readonly browsereditor_frame: (a: number, b: number) => [number, number, number, number];
    readonly browsereditor_host_result: (a: number, b: number, c: number, d: number, e: number, f: number) => void;
    readonly browsereditor_key: (a: number, b: number, c: number, d: number, e: number, f: number, g: number, h: number) => void;
    readonly browsereditor_new: (a: number, b: number, c: number, d: number) => [number, number, number];
    readonly browsereditor_open_bundle: (a: number, b: number, c: number, d: number, e: number) => [number, number];
    readonly browsereditor_paint_cpu: (a: number, b: any, c: number) => [number, number];
    readonly browsereditor_pinch: (a: number, b: number, c: number, d: number) => void;
    readonly browsereditor_pointer: (a: number, b: any, c: number, d: number, e: number, f: number) => void;
    readonly browsereditor_recovery_bundle: (a: number) => [number, number, number, number];
    readonly browsereditor_recovery_delta: (a: number, b: number) => [number, number, number, number];
    readonly browsereditor_recovery_revision: (a: number) => [number, number];
    readonly browsereditor_resize: (a: number, b: number, c: number, d: number) => void;
    readonly browsereditor_restore_draft: (a: number, b: number, c: number, d: number) => void;
    readonly browsereditor_save_bundle: (a: number, b: number) => [number, number];
    readonly browsereditor_scroll: (a: number, b: number, c: number, d: number, e: number, f: number) => void;
    readonly browsereditor_source_zip: (a: number) => [number, number];
    readonly browsereditor_state: (a: number) => [number, number, number, number];
    readonly browsereditor_text: (a: number, b: number, c: number, d: number) => void;
    readonly check_google_fonts: (a: number, b: number) => [number, number, number, number];
    readonly compile_export: (a: number, b: number, c: number, d: number) => [number, number, number, number];
    readonly finish_google_fonts_qa: (a: number, b: number, c: number, d: number, e: number, f: number) => [number, number, number, number];
    readonly gpupresenter_open: (a: any, b: number, c: number, d: number) => any;
    readonly gpupresenter_paint: (a: number, b: number, c: number) => [number, number];
    readonly wasm_bindgen_b203eee12e6e0e36___convert__closures_____invoke___wasm_bindgen_b203eee12e6e0e36___JsValue__core_6a51abefd5362b2___result__Result_____wasm_bindgen_b203eee12e6e0e36___JsError___true_: (a: number, b: number, c: any) => [number, number];
    readonly wasm_bindgen_b203eee12e6e0e36___convert__closures_____invoke___js_sys_17dadd71cbdee2c5___Uint8Array__core_6a51abefd5362b2___result__Result_____wasm_bindgen_b203eee12e6e0e36___JsError___true_: (a: number, b: number, c: any) => [number, number];
    readonly wasm_bindgen_b203eee12e6e0e36___convert__closures_____invoke___js_sys_17dadd71cbdee2c5___Function_fn_wasm_bindgen_b203eee12e6e0e36___JsValue_____wasm_bindgen_b203eee12e6e0e36___sys__Undefined___js_sys_17dadd71cbdee2c5___Function_fn_wasm_bindgen_b203eee12e6e0e36___JsValue_____wasm_bindgen_b203eee12e6e0e36___sys__Undefined_______true_: (a: number, b: number, c: any, d: any) => void;
    readonly wasm_bindgen_b203eee12e6e0e36___convert__closures_____invoke___wasm_bindgen_b203eee12e6e0e36___JsValue______true_: (a: number, b: number, c: any) => void;
    readonly __wbindgen_malloc: (a: number, b: number) => number;
    readonly __wbindgen_realloc: (a: number, b: number, c: number, d: number) => number;
    readonly __wbindgen_exn_store: (a: number) => void;
    readonly __externref_table_alloc: () => number;
    readonly __wbindgen_externrefs: WebAssembly.Table;
    readonly __wbindgen_free: (a: number, b: number, c: number) => void;
    readonly __wbindgen_destroy_closure: (a: number, b: number) => void;
    readonly __externref_table_dealloc: (a: number) => void;
    readonly __wbindgen_start: () => void;
}

export type SyncInitInput = BufferSource | WebAssembly.Module;

/**
 * Instantiates the given `module`, which can either be bytes or
 * a precompiled `WebAssembly.Module`.
 *
 * @param {{ module: SyncInitInput }} module - Passing `SyncInitInput` directly is deprecated.
 *
 * @returns {InitOutput}
 */
export function initSync(module: { module: SyncInitInput } | SyncInitInput): InitOutput;

/**
 * If `module_or_path` is {RequestInfo} or {URL}, makes a request and
 * for everything else, calls `WebAssembly.instantiate` directly.
 *
 * @param {{ module_or_path: InitInput | Promise<InitInput> }} module_or_path - Passing `InitInput` directly is deprecated.
 *
 * @returns {Promise<InitOutput>}
 */
export default function __wbg_init (module_or_path?: { module_or_path: InitInput | Promise<InitInput> } | InitInput | Promise<InitInput>): Promise<InitOutput>;
