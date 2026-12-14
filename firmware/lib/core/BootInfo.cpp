// SPDX-License-Identifier: MIT
// Reset reason, boot id and restart counter - restart diagnosis.
#include "BootInfo.h"

#include <cstdio>

namespace wk {

ResetCause resetCauseFromEsp(int r) {
  switch (r) {
    case 0: return ResetCause::Unknown;
    case 1: return ResetCause::PowerOn;
    case 2: return ResetCause::ExternalPin;
    case 3: return ResetCause::Software;
    case 4: return ResetCause::Panic;
    case 5: return ResetCause::InterruptWdt;
    case 6: return ResetCause::TaskWdt;
    case 7: return ResetCause::OtherWdt;
    case 8: return ResetCause::DeepSleep;
    case 9: return ResetCause::Brownout;
    case 10: return ResetCause::Sdio;
    default: return ResetCause::Unknown;
  }
}

const char* resetCauseCode(ResetCause c) {
  switch (c) {
    case ResetCause::PowerOn: return "poweron";
    case ResetCause::ExternalPin: return "ext";
    case ResetCause::Software: return "sw";
    case ResetCause::Panic: return "panic";
    case ResetCause::InterruptWdt: return "int_wdt";
    case ResetCause::TaskWdt: return "task_wdt";
    case ResetCause::OtherWdt: return "wdt";
    case ResetCause::DeepSleep: return "deepsleep";
    case ResetCause::Brownout: return "brownout";
    case ResetCause::Sdio: return "sdio";
    case ResetCause::Unknown:
    default: return "unknown";
  }
}

const char* resetCauseText(ResetCause c) {
  switch (c) {
    case ResetCause::PowerOn:
      return "Einschalten (Spannung angelegt)";
    case ResetCause::ExternalPin:
      return "Reset-Taste oder Reset-Pin";
    case ResetCause::Software:
      return "Neustart aus dem Programm (Update oder Bedienung)";
    case ResetCause::Panic:
      return "Absturz im Programm (Ausnahme)";
    case ResetCause::InterruptWdt:
      return "Interrupt-Wachhund - eine Unterbrechung lief zu lange";
    case ResetCause::TaskWdt:
      return "Task-Wachhund - eine Task kam nicht mehr zum Zug";
    case ResetCause::OtherWdt:
      return "Wachhund";
    case ResetCause::DeepSleep:
      return "Aufwachen aus dem Tiefschlaf";
    case ResetCause::Brownout:
      return "Spannungseinbruch (Brownout) - die Versorgung brach ein";
    case ResetCause::Sdio:
      return "Neustart ueber SDIO";
    case ResetCause::Unknown:
    default:
      return "unbekannt";
  }
}

bool resetCauseIsSuspicious(ResetCause c) {
  switch (c) {
    case ResetCause::Panic:
    case ResetCause::InterruptWdt:
    case ResetCause::TaskWdt:
    case ResetCause::OtherWdt:
    case ResetCause::Brownout:
      return true;
    // Einschalten, Reset-Taste, gewollter Neustart aus dem Programm und
    // ein unbekannter Grund sind keine Stoerung. "Unbekannt" bewusst
    // nicht: Es kommt beim ersten Start mancher Module vor und waere
    // als Warnung nur Rauschen.
    default:
      return false;
  }
}

std::string BootInfo::summary() const {
  char buf[200];
  if (restarts_since_power_on == 0) {
    std::snprintf(buf, sizeof(buf), "Start: %s", text());
  } else {
    std::snprintf(buf, sizeof(buf),
                  "Start: %s - %u. Neustart seit dem Einschalten", text(),
                  static_cast<unsigned>(restarts_since_power_on));
  }
  return std::string(buf);
}

uint32_t BootInfo::nextCounter(ResetCause cause, uint32_t stored) {
  // Einschalten setzt den Zaehler zurueck: Ab hier beginnt eine neue
  // Betriebszeit, und nur innerhalb einer solchen ist die Zahl
  // aussagekraeftig ("seit dem Einschalten sechsmal neu gestartet").
  if (cause == ResetCause::PowerOn) return 0;
  // Nicht ueberlaufen lassen - eine Zahl, die bei 0 wieder anfaengt,
  // waere schlimmer als eine, die stehen bleibt.
  if (stored >= 0xFFFFFFFEu) return stored;
  return stored + 1;
}

}  // namespace wk
