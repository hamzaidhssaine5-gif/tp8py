import csv
from datetime import datetime
from pathlib import Path

class BatchProcessor:
    def __init__(self, input_csv, log_file="journal.log"):
        self.input_csv = Path(input_csv)
        self.log_file = Path(log_file)
        self.csv_file = None
        self.log = None
        self.reader = None

    def __enter__(self):
        try:
            self.csv_file = self.input_csv.open("r", newline='', encoding="utf-8")
            self.reader = csv.reader(self.csv_file)
            self.log = self.log_file.open("a", encoding="utf-8")
            self._log(f"Démarrage du traitement du fichier {self.input_csv}")
            return self
        except Exception as e:
            self._safe_close()
            raise RuntimeError(f"Erreur à l'ouverture des fichiers : {e}")

    def process_lines(self):
        if not self.reader:
            raise RuntimeError("Le fichier CSV n'est pas ouvert.")
        for lineno, row in enumerate(self.reader, start=1):
            try:
                print(f"Ligne {lineno} : {row}")
                self._log(f"Traitement ligne {lineno} : {row}")
            except Exception as e:
                self._log(f"Erreur traitement ligne {lineno} : {e}")
                continue

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self._log(f"Exception levée : {exc_type.__name__} - {exc_val}")
        self._log(f"Fin du traitement du fichier {self.input_csv}")
        self._safe_close()

    def _log(self, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            self.log.write(f"[{timestamp}] {message}\n")
            self.log.flush()
        except Exception as e:
            print(f"Erreur lors de l’écriture dans le log : {e}")

    def _safe_close(self):
        try:
            if self.csv_file and not self.csv_file.closed:
                self.csv_file.close()
        except Exception as e:
            print(f"Erreur fermeture CSV : {e}")
        try:
            if self.log and not self.log.closed:
                self.log.close()
        except Exception as e:
            print(f"Erreur fermeture log : {e}")

if __name__ == "__main__":
    try:
        with BatchProcessor("operations.csv") as batch:
            batch.process_lines()
    except Exception as e:
        print(f"Erreur lors du traitement batch : {e}")
