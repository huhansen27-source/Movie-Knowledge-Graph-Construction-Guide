import pandas as pd
import time

print("开始处理数据，这可能需要几分钟的时间...\n")
start_time = time.time()

# ==========================================
# 步骤 1: 处理电影节点 (movies_nodes.csv)
# ==========================================
print("1. 正在处理电影数据 (title.basics.tsv)...")

# na_values='\\N' 是关键：让 pandas 把 '\N' 直接识别为空值 (NaN)
# dtype 设置可以减少内存消耗
movies_df = pd.read_csv('title.basics.tsv', sep='\t', na_values='\\N',
                        dtype={'startYear': str, 'tconst': str, 'titleType': str})

# 将年份转换为数字，无法转换的变为 NaN
movies_df['startYear'] = pd.to_numeric(movies_df['startYear'], errors='coerce')

# 核心过滤：只要电影 (movie) 且年份大于等于 2020 年
filtered_movies = movies_df[(movies_df['titleType'] == 'movie') & (movies_df['startYear'] >= 2020)]

# 只保留我们需要的列，并保存为 CSV
movies_to_save = filtered_movies[['tconst', 'primaryTitle', 'startYear', 'genres']]
movies_to_save.to_csv('movies_nodes.csv', index=False, encoding='utf-8')

# 提取出有效的电影 ID 集合，供下一步使用
valid_movie_ids = set(filtered_movies['tconst'])
print(f"   -> 成功提取 {len(valid_movie_ids)} 部电影，已保存至 movies_nodes.csv\n")

# 清理内存
del movies_df
del filtered_movies


# ==========================================
# 步骤 2: 处理关系/边 (movie_person_edges.csv)
# ==========================================
print("2. 正在处理关系数据 (title.principals.tsv)...")

# 因为这个文件极其巨大，我们采用 chunksize 分块读取，每次读 100 万行，防止内存撑爆
chunk_size = 1000000
edges_list = []

for chunk in pd.read_csv('title.principals.tsv', sep='\t', na_values='\\N', chunksize=chunk_size):
    # 只保留那些 tconst (电影ID) 存在于我们 valid_movie_ids 集合中的行
    filtered_chunk = chunk[chunk['tconst'].isin(valid_movie_ids)]
    edges_list.append(filtered_chunk)

# 将所有过滤后的小块合并
filtered_edges = pd.concat(edges_list)

# 保留核心关系列：电影ID, 人物ID, 关系类别(导演、演员等)
edges_to_save = filtered_edges[['tconst', 'nconst', 'category']]
edges_to_save.to_csv('movie_person_edges.csv', index=False, encoding='utf-8')

# 提取出有效的人物 ID 集合，供下一步使用
valid_person_ids = set(filtered_edges['nconst'])
print(f"   -> 成功提取 {len(filtered_edges)} 条关系，涉及 {len(valid_person_ids)} 位人物，已保存至 movie_person_edges.csv\n")

# 清理内存
del edges_list
del filtered_edges


# ==========================================
# 步骤 3: 处理人物节点 (persons_nodes.csv)
# ==========================================
print("3. 正在处理人物数据 (name.basics.tsv)...")

persons_list = []
for chunk in pd.read_csv('name.basics.tsv', sep='\t', na_values='\\N', chunksize=chunk_size):
    # 只保留我们需要的这些人物 ID
    filtered_chunk = chunk[chunk['nconst'].isin(valid_person_ids)]
    persons_list.append(filtered_chunk)

filtered_persons = pd.concat(persons_list)

# 保留核心列
persons_to_save = filtered_persons[['nconst', 'primaryName', 'birthYear']]
persons_to_save.to_csv('persons_nodes.csv', index=False, encoding='utf-8')

print(f"   -> 成功提取人物详细信息，已保存至 persons_nodes.csv\n")

print(f"全部处理完成！总耗时: {round(time.time() - start_time, 2)} 秒。")