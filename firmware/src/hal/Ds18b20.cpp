// SPDX-License-Identifier: MIT
// DS18B20 temperature sensors over 1-Wire.
#include "Ds18b20.h"

#include <Arduino.h>
#include <DallasTemperature.h>
#include <OneWire.h>

#include <cstdio>

namespace wk {

bool Ds18b20::begin(int pin) {
  wire_ = new OneWire(static_cast<uint8_t>(pin));
  dallas_ = new DallasTemperature(wire_);
  dallas_->begin();
  dallas_->setWaitForConversion(false);   // nicht blockieren
  dallas_->setResolution(12);
  present_ = (dallas_->getDeviceCount() > 0);
  if (present_) {
    DeviceAddress addr;
    if (dallas_->getAddress(addr, 0)) {
      std::snprintf(rom_id_, sizeof(rom_id_), "%02X%02X%02X%02X%02X%02X%02X%02X",
                    addr[0], addr[1], addr[2], addr[3], addr[4], addr[5],
                    addr[6], addr[7]);
    }
    dallas_->requestTemperatures();
    pending_ = true;
    requested_ms_ = millis();
  }
  return present_;
}

void Ds18b20::update(uint32_t now_ms) {
  if (dallas_ == nullptr) return;

  if (!pending_) {
    dallas_->requestTemperatures();
    pending_ = true;
    requested_ms_ = now_ms;
    return;
  }
  if (now_ms - requested_ms_ < kConversionMs) return;

  const float t = dallas_->getTempCByIndex(0);
  pending_ = false;
  if (t <= DEVICE_DISCONNECTED_C || t < kPlausibleMin || t > kPlausibleMax) {
    valid_ = false;
    ++errors_;
    // Fuehler ggf. neu suchen (Wackelkontakt)
    if (errors_ % 10 == 0) present_ = (dallas_->getDeviceCount() > 0);
  } else {
    celsius_ = t;
    valid_ = true;
    present_ = true;
  }
}

}  // namespace wk
