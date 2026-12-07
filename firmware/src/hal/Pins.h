// =====================================================================
// Zentrale Pinbelegung - ESP32-S3-DevKitC-1 (N16R8)
// Dokumentation und Begruendung: docs/Steuerung-Hardware.md, Abschnitt 2
// =====================================================================
#pragma once

#include <cstdint>

namespace pins {

// --- Motoransteuerung ------------------------------------------------
constexpr int ESC_PWM = 4;        // Servosignal 50 Hz / 1000-2000 us (LEDC 0)

// --- Drehzahl --------------------------------------------------------
constexpr int HALL = 5;           // 1 Impuls pro Umdrehung, Pull-up extern

// --- I2C (INA226) ----------------------------------------------------
constexpr int I2C_SDA = 8;
constexpr int I2C_SCL = 9;
constexpr int INA_ALERT = 7;      // optional, -1 wenn nicht verdrahtet

// --- SPI (ADXL345, FSPI-Default des ESP32-S3) ------------------------
constexpr int SPI_MOSI = 11;
constexpr int SPI_SCLK = 12;
constexpr int SPI_MISO = 13;
constexpr int ADXL_CS = 10;
constexpr int ADXL_INT1 = 15;     // FIFO-Watermark

// --- 1-Wire (DS18B20) ------------------------------------------------
constexpr int ONEWIRE = 16;

// --- Not-Aus-Rueckmeldung (Hilfskontakt, Ruhestromprinzip) -----------
constexpr int ESTOP_SENSE = 17;
constexpr bool ESTOP_SENSE_ENABLED = false;   // true, wenn Hilfskontakt verdrahtet

// --- Anzeige ---------------------------------------------------------
constexpr int BUZZER = 18;        // optional, -1 wenn nicht verdrahtet
constexpr int LED_RGB = 48;       // WS2812 des DevKitC-1 v1.1 (v1.0: 38)

}  // namespace pins
