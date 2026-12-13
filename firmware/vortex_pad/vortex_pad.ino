#include <Arduino.h>
#include <BLE2902.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"

#include "fan_command.h"

constexpr uint8_t kFanPin = 25;
constexpr uint32_t kPwmHz = 250;
constexpr uint8_t kPwmBits = 10;
constexpr uint32_t kMaxPwm = (1U << kPwmBits) - 1;
constexpr uint32_t kCommandTimeoutMs = 10000;
constexpr size_t kMaxCommand = 20;
constexpr char kService[] = "8c817f1c-f367-4e2e-90d4-b7cd63a14994";
constexpr char kCommand[] = "8c817f1d-f367-4e2e-90d4-b7cd63a14994";
constexpr char kAck[] = "8c817f1e-f367-4e2e-90d4-b7cd63a14994";

SemaphoreHandle_t fanLock;
BLECharacteristic* acknowledgment;
bool bleConnected = false;
bool bleLeaseActive = false;
uint32_t lastBleCommand = 0;

const char* applyCommand(const FanCommand& command, bool fromBle) {
    if (command.error == FanCommand::Error::Format) {
        return "ERR FORMAT";
    }
    if (command.error == FanCommand::Error::Range) {
        return "ERR RANGE";
    }

    xSemaphoreTake(fanLock, portMAX_DELAY);
    const char* error = nullptr;
    if (fromBle != bleConnected) {
        error = "ERR BUSY";
    } else if (!ledcWrite(kFanPin, (command.duty * kMaxPwm + 50) / 100)) {
        error = "ERR PWM";
    } else if (fromBle) {
        lastBleCommand = millis();
        bleLeaseActive = true;
    }
    xSemaphoreGive(fanLock);
    return error;
}

void replyTo(const char* payload, size_t length, bool fromBle) {
    const FanCommand command = parseFanCommand(payload, length);
    const char* error = applyCommand(command, fromBle);
    const char* separator = command.token[0] ? " " : "";
    char reply[21];
    if (error) {
        snprintf(reply, sizeof(reply), "%s%s%s", error, separator, command.token);
    } else {
        snprintf(reply, sizeof(reply), "OK %u%s%s", command.duty, separator, command.token);
    }

    if (fromBle) {
        acknowledgment->setValue(reply);
        acknowledgment->notify();
    } else {
        Serial.println(reply);
    }
}

class ServerEvents : public BLEServerCallbacks {
    void onConnect(BLEServer*) override {
        xSemaphoreTake(fanLock, portMAX_DELAY);
        bleConnected = true;
        bleLeaseActive = false;
        ledcWrite(kFanPin, 0);
        xSemaphoreGive(fanLock);
    }

    void onDisconnect(BLEServer* server) override {
        xSemaphoreTake(fanLock, portMAX_DELAY);
        bleConnected = false;
        bleLeaseActive = false;
        ledcWrite(kFanPin, 0);
        xSemaphoreGive(fanLock);
        server->startAdvertising();
    }
};

class CommandEvents : public BLECharacteristicCallbacks {
    void onWrite(BLECharacteristic* characteristic) override {
        const String payload = characteristic->getValue();
        replyTo(payload.c_str(), payload.length(), true);
    }
};

void setup() {
    Serial.begin(115200);
    pinMode(kFanPin, OUTPUT);
    digitalWrite(kFanPin, LOW);
    fanLock = xSemaphoreCreateMutex();
    if (!fanLock || !ledcAttach(kFanPin, kPwmHz, kPwmBits) || !ledcWrite(kFanPin, 0)) {
        Serial.println("Fan PWM initialization failed");
        while (true) {
            delay(1000);
        }
    }

    BLEDevice::init("Vortex Pad");
    BLEServer* server = BLEDevice::createServer();
    server->setCallbacks(new ServerEvents);
    BLEService* service = server->createService(kService);
    acknowledgment = service->createCharacteristic(kAck, BLECharacteristic::PROPERTY_NOTIFY);
    acknowledgment->addDescriptor(new BLE2902);
    service->createCharacteristic(kCommand, BLECharacteristic::PROPERTY_WRITE)
        ->setCallbacks(new CommandEvents);
    service->start();

    BLEAdvertising* advertising = BLEDevice::getAdvertising();
    advertising->addServiceUUID(kService);
    advertising->setScanResponse(true);
    BLEDevice::startAdvertising();
    Serial.println("Vortex Pad ready");
}

void readSerial() {
    static char line[kMaxCommand];
    static size_t used = 0;
    static bool overflow = false;

    for (unsigned count = 0; count < 32 && Serial.available(); ++count) {
        const char value = static_cast<char>(Serial.read());
        if (value == '\n') {
            if (overflow) {
                Serial.println("ERR FORMAT");
            } else if (used) {
                replyTo(line, used, false);
            }
            used = 0;
            overflow = false;
        } else if (value != '\r') {
            if (used < sizeof(line)) {
                line[used++] = value;
            } else {
                overflow = true;
            }
        }
    }
}

void loop() {
    xSemaphoreTake(fanLock, portMAX_DELAY);
    if (bleLeaseActive && millis() - lastBleCommand >= kCommandTimeoutMs) {
        ledcWrite(kFanPin, 0);
        bleLeaseActive = false;
    }
    xSemaphoreGive(fanLock);
    readSerial();
    delay(5);
}
