# get some idea of the dataset and clean up

library(ggplot2)

data_dir <- file.path("finproj", "data")
res_dir <- file.path("finproj", "results")

df_all <- read.csv(file.path(data_dir, "appendicitis_all.csv"),
  na.strings = c("", "NA"))

# Treat whitespace-only fields as missing, including in quoted text.
df_all[] <- lapply(df_all, function(column) {
  if (is.character(column)) {
    column <- trimws(column)
    column[column %in% c("", "NA")] <- NA_character_
  }
  column
})

# clean up missing
df_all <- df_all[complete.cases(df_all[c("Sex", "Diagnosis")]), , drop = FALSE]

# Keep columns with less than 5% missing values, 
# then keep patients with values in every retained column
max_missing_fraction <- 0.05
keep_columns <- colMeans(is.na(df_all)) <= max_missing_fraction
df_all <- df_all[, keep_columns, drop = FALSE]
df_all <- df_all[complete.cases(df_all), , drop = FALSE]
rownames(df_all) <- NULL
# stopifnot(nrow(df_all) > 0, !anyNA(df_all))


message(sprintf("Cleaned data: %d patients, %d columns.", nrow(df_all), ncol(df_all)))
write.csv(df_all, file.path(data_dir, "clean_appendicitics.csv"), row.names = FALSE)

dir.create(res_dir, recursive = TRUE, showWarnings = FALSE)

age_dist <- ggplot(df_all, aes(x = Age)) +
  geom_histogram(binwidth = 1, fill = "steelblue", color = "black") +
  labs(title = "Age of patients", x = "Age", y = "Count") +
  theme_minimal()
ggsave(file.path(res_dir, "age_distribution.png"), plot = age_dist, width = 8, height = 6, dpi = 300)

gender_diagnosis <- ggplot(df_all, aes(x = Sex, fill = Diagnosis)) +
  geom_bar(position = "fill") +
  labs(title = "Gender and Diagnosis", x = "Gender", y = "Proportion") +
  scale_fill_manual(values = c("orange", "purple")) +
  theme_minimal()
ggsave(file.path(res_dir, "gender_diagnosis.png"), plot = gender_diagnosis, width = 5, height = 5, dpi = 300)
