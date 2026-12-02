Processed data for study A.

Files in this folder are built by the scripts in ../code from the original downloads.
Original downloads are never edited; anything cleaned or derived is saved here.
Each file is described in ../data_log.md (which original file it comes from and what was done).

Files included:
  anon_contexts.csv, anon_contexts.md
      Anonymised market descriptions for the seven response dates, in a numeric and a
      vague version. Built by code/03b_build_contexts.py from Robert Shiller's
      "U.S. Stock Markets 1871-Present and CAPE Ratio" (ie_data.xls).
  personas.csv
      The 50 institutional-investor personas. Built by code/04_build_personas.py
      (seed 20261130).

Files not included:
  yale_monthly_long_1995_2002.csv, yale_waves_1995_2002.csv
      Monthly and half-yearly values of the Yale/Shiller confidence indices.
      They are built by code/01_prepare_yale.py from the Yale data, which may not be
      redistributed. Download the data from the source given in the main README and run
      that script to rebuild them.
