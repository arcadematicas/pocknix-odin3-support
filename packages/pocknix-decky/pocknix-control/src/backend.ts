import { call } from "@decky/api";
import type { Config, ConfigExportResult, ConfigImportResult, ConfigPreview, HdrStatus, LedConfig, LedSideKey, MakoStatus, OledCareStatus, SdcardInfo, ShareStatus, SnapshotStatus, Tweaks, UpdateInfo, UpdateStatus } from "./types";

export const getConfig = () => call<[], Config>("get_config");
export const sendReport = (text: string, kind: "bug" | "idea", areas: string[]) =>
  call<[string, string, string[]], { ok: boolean; issue?: string; error?: string; detail?: string }>(
    "send_report", text, kind, areas);
export const collectReport = (text: string, areas: string[]) =>
  call<[string, string[]], { ok: boolean; path?: string; error?: string; detail?: string }>(
    "collect_report", text, areas);
export const setFanMode = (mode: string) => call<[string], Config>("set_fan_mode", mode);
export const setLavdMode = (mode: string) => call<[string], Config>("set_lavd_mode", mode);
export const setScxScheduler = (scheduler: string) => call<[string], Config>("set_scx_scheduler", scheduler);
export const setScxMode = (mode: string) => call<[string], Config>("set_scx_mode", mode);
export const saveTweaks = (data: Tweaks) => call<[Tweaks], Config>("save_tweaks", data);
export const patchTweaks = (appid: string, fields: Record<string, any>) =>
  call<[string, Record<string, any>], Config>("patch_tweaks", appid, fields);
export const exportConfig = (appid: string, name: string, basename: string, allowOverwrite: boolean) =>
  call<[string, string, string, boolean], ConfigExportResult>("export_config", appid, name, basename, allowOverwrite);
export const configDir = () => call<[], string>("config_dir");
export const readConfig = (path: string) => call<[string], ConfigPreview>("read_config", path);
export const applyConfig = (path: string, sourceAppid: string, targetAppid: string, targetName: string) =>
  call<[string, string, string, string], ConfigImportResult>("apply_config", path, sourceAppid, targetAppid, targetName);
export const setLed = (side: LedSideKey, r: number, g: number, b: number, brightness: number) =>
  call<[LedSideKey, number, number, number, number], LedConfig>("set_led", side, r, g, b, brightness);
export const setLedSideEnabled = (side: "left" | "right", enabled: boolean) =>
  call<["left" | "right", boolean], LedConfig>("set_led_side_enabled", side, enabled);
export const setLedLinked = (linked: boolean) => call<[boolean], LedConfig>("set_led_linked", linked);
export const setLedEnabled = (enabled: boolean) => call<[boolean], LedConfig>("set_led_enabled", enabled);
export const setLedSides = (sides: boolean) => call<[boolean], LedConfig>("set_led_sides", sides);
export interface CleanupItem { id: string; label: string; description: string; size: number; advanced: boolean }
export interface CleanupScan { items: CleanupItem[]; total: number; free: number; diskTotal: number }
export interface CleanupResult { freed: number; errors: string[] }
export interface BiggestEntry { path: string; size: number }

export interface SystemBattery { available: boolean; capacity?: number | null; status?: string | null; health?: string | null; cycles?: number | null; currentNow?: number | null; voltageNow?: number | null }
export interface SystemBacklight { available: boolean; value?: number; max?: number; percent?: number }
export interface GyroStatus { supported: boolean; enabled: boolean; orientation: string }

export interface SystemStatus { profile: string | null; profiles: { id: string; label: string }[]; battery: SystemBattery; backlight: SystemBacklight }

export const systemStatus = () => call<[], SystemStatus>("system_status");

// Escritorio: sabor de Plasma que se abre al salir del modo juego (plasma |
// el sabor elegido). El switch cierra Steam, asi que la UI no debe esperar nada mas.
export const desktopFlavour = () => call<[], string>("desktop_flavour");
export const setDesktopFlavour = (name: string) => call<[string], string>("set_desktop_flavour", name);
export const switchToDesktop = (name: string) => call<[string], boolean>("switch_to_desktop", name);

export const cleanupScan = () => call<[], CleanupScan>("cleanup_scan");
export const cleanupRun = (ids: string[]) => call<[string[]], CleanupResult>("cleanup_run", ids);
export const cleanupBiggest = () => call<[], BiggestEntry[]>("cleanup_biggest");

export const oledCareStatus = () => call<[], OledCareStatus>("oled_care_status");
export const runOledRefresher = (duration?: number, passes?: number) => call<[number | undefined, number | undefined], OledCareStatus>("run_oled_refresher", duration, passes);
export const detectSdcard = () => call<[], SdcardInfo>("detect_sdcard");
export const formatSdcard = (label: string) => call<[string], SdcardInfo>("format_sdcard", label);
export const shareStatus = () => call<[], ShareStatus>("share_status");
export const setShare = (on: boolean) => call<[boolean], ShareStatus>("set_share", on);
export const installSamba = () => call<[], ShareStatus>("install_samba");
export const checkUpdates = () => call<[], UpdateInfo[]>("check_updates");
export const startUpdate = () => call<[], UpdateStatus>("start_update");
export const updateStatus = () => call<[], UpdateStatus>("update_status");
export const snapshotStatus = () => call<[], SnapshotStatus>("snapshot_status");
export const startRollback = (id: string) => call<[string], SnapshotStatus>("start_rollback", id);
export const rebootSystem = () => call<[], boolean>("reboot_system");
export const makoStatus = () => call<[], MakoStatus>("mako_status");

// HDR de gamescope (atomos X11 en su Xwayland). El cliente Steam ARM64 no
// expone el toggle del QAM, asi que se controla desde aqui.
export const gyroStatus = () => call<[], GyroStatus>("gyro_status");
export const setGyroEnabled = (enabled: boolean) => call<[boolean], GyroStatus>("set_gyro_enabled", enabled);
export const setGyroOrientation = (orientation: string) => call<[string], GyroStatus>("set_gyro_orientation", orientation);
export const hdrStatus = () => call<[], HdrStatus>("hdr_status");
export const setHdr = (enabled: boolean) => call<[boolean], HdrStatus>("set_hdr", enabled);

// Acceso remoto (SSH): pocknix-ssh es la unica implementacion; aqui solo el interruptor.
export interface SshStatus { available: boolean; on: boolean; active: boolean }
export const sshStatus = () => call<[], SshStatus>("ssh_status");
export const setSsh = (on: boolean) => call<[boolean], SshStatus>("set_ssh", on);

// Consumo por suspension: ultimos ciclos pre/post del hook de bateria.
export interface SleepCycle { from: string; to: string; duration: string; cap0: string; cap1: string; delta: string; rate: string; watts: string; verdict: string }
export interface SleepReport { available: boolean; rows: SleepCycle[]; summary: string; error?: string }
export const sleepReport = (cycles?: number) => call<[number | undefined], SleepReport>("sleep_report", cycles);

// Calibracion guiada del mando (CLI pocknix-gamepad-calibration).
export interface CalibStatus { available: boolean; driver: string; saved: boolean; running: boolean; stale_intercept?: boolean; defaults_recorded?: boolean; error?: string }
export interface CalibState {
  running: boolean;
  phase?: string | null;
  step?: number;
  steps?: number;
  control?: string;
  kind?: string;
  direction?: string;
  stage?: string;
  progress?: number;
  live?: Record<string, number>;
  result?: Record<string, number>;
  warning?: string;
  error?: string;
  exit?: number | null;
}
export const calibStatus = () => call<[], CalibStatus>("calib_status");
export const calibStart = () => call<[], CalibState>("calib_start");
export const calibPoll = () => call<[], CalibState>("calib_poll");
export const calibAction = (action: "save" | "discard") => call<[string], CalibState>("calib_action", action);
export const calibReset = () => call<[], CalibStatus>("calib_reset");
