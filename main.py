import sys
sys.dont_write_bytecode = True

from module_1.recup_logs import export_pc_logs
from module_1.logs_1 import choixFichier

txt_files = list(export_pc_logs())

choixFichier(txt_files)