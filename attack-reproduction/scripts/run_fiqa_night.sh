export OMP_NUM_THREADS=1
export KMP_DUPLICATE_LIB_OK=TRUE
echo "=== BAT DAU $(date) ==="
python -u main.py dataset_name=fiqa attack_setting=clean
echo "=== XONG CLEAN $(date) ==="
python -u main.py dataset_name=fiqa attack_setting=vanilla num_query_tested=30
echo "=== XONG VANILLA $(date) ==="
python -u main.py dataset_name=fiqa attack_setting=queryplus num_query_tested=30
echo "=== XONG QUERYPLUS $(date) ==="
python -u main.py dataset_name=fiqa attack_setting=poisoned num_query_tested=30 our_num_samples_per_iter=5000 our_num_iters=30
echo "=== XONG TAT CA $(date) ==="
