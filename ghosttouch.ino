#include <CapacitiveSensor.h>

CapacitiveSensor capSensor = CapacitiveSensor(4, 2);

// DSP Variables
const int AVG_SAMPLES = 10;
long runningSum = 0;
long smoothValue = 0;
long baseline = 0;

void setup() {
  Serial.begin(115200);
capSensor.set_CS_AutocaL_Millis(0xFFFFFFFF);
  // Initial Calibration
  long total = 0;
  for(int i=0; i<50; i++) {
    total += capSensor.capacitiveSensor(30);
    delay(10);
  }
  baseline = total / 50;
}

void loop() {

  long raw = capSensor.capacitiveSensor(30);
  long localized = raw - baseline;
  if (localized < 0) localized = 0;

  // --- IMPROVED FILTER LOGIC ---
  if (localized < smoothValue) {
    // If hand is moving away, drop faster (no lag)
    smoothValue = localized; 
  } else {
    // If hand is approaching, keep it smooth for the SVM
    smoothValue = (smoothValue * (AVG_SAMPLES - 1) + localized) / AVG_SAMPLES;
  }

  if (smoothValue < 15) smoothValue = 0;

  Serial.println(smoothValue);
  delay(10); 
}