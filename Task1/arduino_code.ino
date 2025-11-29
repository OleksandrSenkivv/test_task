
const int ANALOG_PIN = A0;      
const float V_REF = 5.0;        
const int BIT_RESOLUTION = 10;  
const int ADC_MAX_VALUE = 1023; 
const int SAMPLES_PER_NPLC = 200; 

void setup() {
  Serial.begin(9600); 
  pinMode(ANALOG_PIN, INPUT);
  Serial.println("MCU Ready. Send NPLC command (e.g., READ_NPLC,5)");
}

void loop() {
  //Checking whether data is available for receiving
  if (Serial.available() > 0) {
    //Receiving and processing a command
    String inputString = Serial.readStringUntil('\n');
    inputString.trim();

    if (inputString.startsWith("READ_NPLC,")) {
      
      int separatorIndex = inputString.indexOf(',');
      String nplcStr = inputString.substring(separatorIndex + 1);
      int nplcValue = nplcStr.toInt();
      
      if (nplcValue == 1 || nplcValue == 5 || nplcValue == 10) {
        //Measuring and sending voltage
        float voltage = measureVoltageNPLC(nplcValue);
        Serial.print("V=");
        Serial.println(voltage, 4);
        
      } else {
        Serial.println("Error: Invalid NPLC value.");
      }
    }
  }
}

float measureVoltageNPLC(int nplc) {
  //Determines the total number of ADC readings to be performed
  long numSamples = (long)nplc * SAMPLES_PER_NPLC;
  long totalRawReading = 0;

  //Calculates the arithmetic mean of all collected values
  for (long i = 0; i < numSamples; i++) {
    totalRawReading += analogRead(ANALOG_PIN);
  }

  float avgRawReading = (float)totalRawReading / numSamples;
  float voltage = avgRawReading * (V_REF / ADC_MAX_VALUE);
  return voltage;
  
}
