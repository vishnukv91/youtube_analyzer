from outliers import find_outliers

queries = ["Call of Duty Mobile", "CODM", "COD Mobile live", "CODM tips"]
results = find_outliers(queries, region=None, days=14)
print(f"{len(results)} videos\n")
for v in results[:20]:
    print(f"{v['outlier_score']:6.1f}x  {v['subscribers']:>9,} subs  {v['title'][:60]}")