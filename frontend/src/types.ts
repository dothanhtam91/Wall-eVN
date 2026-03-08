export interface BBox {
  label: string;
  bbox: [number, number, number, number]; // x, y, w, h (pixels)
  center: [number, number]; // cx, cy
}

export interface SystemStatus {
  state: "init" | "detecting_objects" | "target_selected" | "executing_pick" | "success" | "error" | "emergency_stop";
  objects: BBox[];
  selected_index: number;
  selected_object: { label: string } | null;
  robot_connected: boolean;
  eeg_connected: boolean;
  pipeline: "idle" | "waiting" | "active" | "success" | "error" | "stopped";
  /** ML-detected state: "clench" | "normal" */
  eeg_state?: string;
  /** Whether ML clench model is loaded */
  eeg_ml_loaded?: boolean;
}

export interface WebSocketMessage {
  frame: string | null; // Base64 JPEG
  status: SystemStatus;
  eeg_signal?: number[]; // Downsampled EEG channel for live display
}
