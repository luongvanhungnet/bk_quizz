assert metadata['sha256']=='15abd9559f77218aac5b5115c01b6e16d16027a0f59214df638fbf0bf7d5508d'
print('All 50 outputs downloaded; archive and frozen input SHA256 verified locally. Releasing T4 now.')
from google.colab import runtime
runtime.unassign()
