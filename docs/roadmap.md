# IBVAP Development Roadmap

## Tier 1 MVP (Current)

**Status:** In Development

**Completion Target:** Phase-by-phase implementation

### Phases

| Phase | Description | Status |
|-------|-------------|--------|
| 0 | Repository initialization | ✅ Complete |
| 1 | Project scaffolding + configuration | ✅ Complete |
| 2 | Video ingestion | ✅ Complete |
| 3 | Pretrained detection | ✅ Complete |
| 4 | Object tracking | ✅ Complete |
| 5 | Virtual zones | ✅ Complete |
| 6 | Intrusion/rule engine | ✅ Complete |
| 7 | Event persistence | ✅ Complete |
| 8 | Real-time alerts | ✅ Complete |
| 9 | Dashboard | ✅ Complete |
| 10 | Testing + evaluation | 🔄 In Progress |
| 11 | Docker/deployment | ✅ Complete |

### Tier 1 Features

- [x] RTSP video ingestion
- [x] Local video file support
- [x] YOLO-based detection
- [x] ByteTrack multi-object tracking
- [x] Polygon zone definition
- [x] Point-in-polygon detection
- [x] Rule-based intrusion detection
- [x] Event creation and storage
- [x] Evidence snapshot capture
- [x] WebSocket real-time alerts
- [x] React dashboard
- [x] Camera management API
- [x] Zone management API
- [x] Event management API
- [x] Camera health monitoring
- [x] Docker deployment

---

## Tier 2 (Future)

**Status:** Planned

**Prerequisites:** Tier 1 complete and validated

### Planned Features

#### 2.1 Automatic Number Plate Recognition (ANPR)

- License plate detection
- OCR for plate reading
- Vehicle watchlist integration
- Alert on watchlist match

**Architectural Extension:**
```python
class ANPRService:
    def detect_plates(self, frame) -> List[PlateDetection]
    def read_plate(self, plate_image) -> str
    def check_watchlist(self, plate_number) -> Optional[WatchlistMatch]
```

#### 2.2 Facial Recognition System

- Face detection
- Face encoding/extraction
- Identity matching
- Person watchlist
- Alert on known persons

**Architectural Extension:**
```python
class FaceRecognitionService:
    def detect_faces(self, frame) -> List[FaceDetection]
    def encode_face(self, face_image) -> np.ndarray
    def match_face(self, encoding) -> Optional[IdentityMatch]
```

#### 2.3 Night-Time Analytics

- Low-light enhancement
- Thermal camera integration
- Night-specific detection models
- IR illumination detection

#### 2.4 Suspicious Activity Detection

- Loitering detection
- Running/movement analysis
- Abandoned object detection
- Crowd formation detection

#### 2.5 Cross-Camera Tracking

- Multi-camera identity association
- Person re-identification
- Movement path tracking
- Zone-to-zone tracking

#### 2.6 Edge Inference

- Edge device deployment
- Model optimization for edge
- Bandwidth optimization
- Offline operation capability

#### 2.7 Multi-BOP Federation

- Multiple border outpost integration
- Central command dashboard
- Cross-BOP tracking
- Centralized alert management

---

## Technical Debt

### Current Technical Debt

1. **Authentication/Authorization** - Not implemented in Tier 1
2. **Video Clip Recording** - Only snapshots in Tier 1
3. **Visual Zone Editor** - Configuration-based zones only
4. **Model Fine-tuning** - Using pretrained models only
5. **Comprehensive Test Suite** - Basic tests implemented

### Planned Improvements

1. Add JWT-based authentication
2. Implement role-based access control
3. Add video clip capture for evidence
4. Create visual zone editor in dashboard
5. Expand test coverage to >80%
6. Add performance benchmarking
7. Implement proper logging infrastructure
8. Add metrics collection

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 0.1.0 | TBD | Initial MVP (Tier 1) |

---

## Contributing

After Tier 1 completion:

1. Create feature branch from `main`
2. Implement feature with tests
3. Ensure all tests pass
4. Submit PR for review
5. Merge after approval

---

## Risk Assessment

### Tier 1 Risks

| Risk | Impact | Mitigation |
|------|--------|------------|
| Model performance | Medium | Use proven YOLO models; allow model swapping |
| Stream instability | Medium | Implement robust reconnection logic |
| Hardware limitations | Low | Configurable resolution and FPS |
| Database performance | Low | Use PostgreSQL for production |

### Tier 2 Risks

| Risk | Impact | Mitigation |
|------|--------|------------|
| ANPR accuracy varies | High | Test with local plates; consider fine-tuning |
| FRS privacy concerns | High | Implement proper data handling; compliance check |
| Edge deployment complexity | Medium | Start with proven edge platforms |
| Multi-BOP synchronization | High | Design for eventual consistency |

---

## Performance Targets

### Tier 1

| Metric | Target |
|--------|--------|
| Detection FPS | 15-30 |
| Alert Latency | < 2 seconds |
| Camera Support | 1-4 per machine |
| Detection Accuracy | > 80% mAP |

### Tier 2

| Metric | Target |
|--------|--------|
| ANPR Accuracy | > 90% |
| FRS Accuracy | > 85% |
| Cross-Camera ID | > 70% |
| Edge Latency | < 500ms |
