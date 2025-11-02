import requests
import time
import csv

class CsvSensor:
    
    def __init__(self, name, api_key, interval, csv_file):
        self.name = name
        self.api_key = api_key
        self.interval = interval
        self.csv_file = csv_file
        print(f"Device '{self.name}' created. Reading from '{self.csv_file}'.")

    # This is a "generator" function
    def _read_data_from_csv(self):
        try:
            with open(self.csv_file, 'r') as file:
                csv_reader = csv.reader(file)
                # Skip the header row
                next(csv_reader)
                
                # "yield" turns this into a generator
                for row in csv_reader:
                    yield row 
                    
        except FileNotFoundError:
            print(f"[{self.name}]   > ERROR: Could not find file {self.csv_file}")
            return
        except Exception as e:
            print(f"[{self.name}]   > ERROR reading CSV: {e}")
            return

    # The main loop that reads and sends data
    def run_simulation(self):
        print(f"[{self.name}]   > Starting simulation...")
        
        data_generator = self._read_data_from_csv()
        
        for row in data_generator:
            try:
                co2, temp, humid = row[0], row[1], row[2]
                print(f"[{self.name}] Read: CO2={co2}, Temp={temp}, Humid={humid}")

                # --- THIS IS THE CORRECTED LINE ---
                url = f"https://api.thingspeak.com/update?api_key={self.api_key}&field1={co2}&field2={temp}&field3={humid}"
                
                response = requests.get(url)
                if response.status_code == 200:
                    print(f"[{self.name}]   > Success (Entry ID: {response.text})")
                else:
                    print(f"[{self.name}]   > Failed with code {response.status_code}")
                
                print(f"[{self.name}]   > Waiting {self.interval} seconds...")
                time.sleep(self.interval)

            except KeyboardInterrupt:
                print(f"[{self.name}]   > Simulation stopped by user.")
                return
            except Exception as e:
                print(f"[{self.name}]   > Error during loop: {e}")
                
        print(f"[{self.name}]   > --- Simulation Finished: All data sent. ---")