#include "Types.h"

namespace wk {

const char* toString(FanState s) {
  switch (s) {
    case FanState::Locked: return "locked";
    case FanState::Arming: return "arming";
    case FanState::Ready: return "ready";
    case FanState::Running: return "running";
    case FanState::Stopping: return "stopping";
    case FanState::Fault: return "fault";
  }
  return "?";
}

const char* toString(ControlMode m) {
  switch (m) {
    case ControlMode::Speed: return "speed";
    case ControlMode::Throttle: return "throttle";
  }
  return "?";
}

const char* toString(FaultSeverity s) {
  switch (s) {
    case FaultSeverity::None: return "none";
    case FaultSeverity::Soft: return "soft";
    case FaultSeverity::Hard: return "hard";
  }
  return "?";
}

const char* toString(FaultCode c) {
  switch (c) {
    case FaultCode::None: return "none";
    case FaultCode::EStop: return "estop";
    case FaultCode::OverSpeed: return "overspeed";
    case FaultCode::VibrationTrip: return "vibration_trip";
    case FaultCode::VibrationJump: return "vibration_jump";
    case FaultCode::OverCurrent: return "overcurrent";
    case FaultCode::HallLost: return "hall_lost";
    case FaultCode::OverTemp: return "overtemp";
    case FaultCode::UnderVoltage: return "undervoltage";
    case FaultCode::OverVoltage: return "overvoltage";
    case FaultCode::Watchdog: return "watchdog";
    case FaultCode::SensorFail: return "sensor_fail";
    case FaultCode::ManualStop: return "manual_stop";
  }
  return "?";
}

const char* faultText(FaultCode c) {
  switch (c) {
    case FaultCode::None: return "kein Fehler";
    case FaultCode::EStop: return "Not-Aus ausgeloest";
    case FaultCode::OverSpeed: return "Drehzahl ueber Abschaltgrenze";
    case FaultCode::VibrationTrip: return "Vibrationsgrenzwert ueberschritten";
    case FaultCode::VibrationJump: return "ploetzlicher Vibrationsanstieg";
    case FaultCode::OverCurrent: return "Strom ueber Abschaltgrenze";
    case FaultCode::HallLost: return "kein Drehzahlsignal bei laufendem Motor";
    case FaultCode::OverTemp: return "Uebertemperatur am Motor";
    case FaultCode::UnderVoltage: return "Versorgungsspannung zu niedrig";
    case FaultCode::OverVoltage: return "Versorgungsspannung zu hoch";
    case FaultCode::Watchdog: return "kein Lebenszeichen von der Bedienung";
    case FaultCode::SensorFail: return "Messkette ausgefallen";
    case FaultCode::ManualStop: return "Not-Halt ueber die Oberflaeche";
  }
  return "unbekannt";
}

}  // namespace wk
