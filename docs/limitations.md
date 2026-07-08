# Limitations

WissAI is a research and portfolio demo. Its current limitations are:

- It does not implement live EEG device streaming.
- It is not a medical device.
- It is not clinical-grade.
- It is not suitable for emergency, safety-critical, or assistive communication use.
- The current app artefact appears to support only four labels: `go`, `no`, `stop`, and `yes`.
- The local historical CSV dataset appears to cover a broader 10-command scope.
- Public sample data is synthetic and is not evidence of model performance.
- Training/inference preprocessing parity is still being formalised.
- EEG signals vary by user, session, device, environment, electrode contact, noise, fatigue, and
  calibration.
- Model artefact provenance and promotion criteria are incomplete.
- Public artefact hosting is not configured.

Further engineering, validation, governance, and evaluation are required before practical assistive
communication or live control use could be considered.
