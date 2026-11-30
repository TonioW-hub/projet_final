import sys
sys.dont_write_bytecode = True  # pas de __pycache__

from module_1.recup_logs import export_pc_logs

txt_files = export_pc_logs()