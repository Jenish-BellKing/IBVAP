export interface Camera {
  id: string
  name: string
  location: string | null
  stream_url: string
  status: 'online' | 'offline' | 'error'
  last_seen: string | null
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface Zone {
  id: string
  name: string
  camera_id: string
  zone_type: string
  polygon: number[][]
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface Event {
  event_id: string
  event_type: string
  camera_id: string
  zone_id: string | null
  object_type: string
  tracking_id: string | null
  confidence: number | null
  severity: 'low' | 'medium' | 'high' | 'critical'
  status: 'NEW' | 'ACKNOWLEDGED' | 'RESOLVED' | 'FALSE_POSITIVE'
  snapshot_path: string | null
  clip_path: string | null
  timestamp: string
  acknowledged_at: string | null
  acknowledged_by: string | null
  resolved_at: string | null
  resolved_by: string | null
  notes: string | null
  created_at: string
}

export interface Detection {
  class_name: string
  confidence: number
  bbox: {
    x1: number
    y1: number
    x2: number
    y2: number
  }
  timestamp: string
  camera_id: string
}

export interface Track {
  track_id: string
  class_name: string
  confidence: number
  bbox: {
    x1: number
    y1: number
    x2: number
    y2: number
  }
  trajectory: number[][]
  age: number
  hits: number
  is_confirmed: boolean
  timestamp: string
  camera_id: string
}

export interface AlertMessage {
  type: 'EVENT' | 'DETECTION' | 'TRACKING' | 'CAMERA_STATUS'
  data?: Event
  camera_id?: string
  detections?: Detection[]
  tracks?: Track[]
  frame_id?: number
  timestamp: string
}

export interface EventStats {
  total: number
  new: number
  acknowledged: number
  resolved: number
  false_positive: number
}
