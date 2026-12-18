library(ggplot2)
library(rpart)
library(rpart.plot)
library(randomForest)

# initialization
data_dir <- file.path("finproj", "data")
results_dir <- file.path("finproj", "results")
dir.create(results_dir, showWarnings = FALSE)

patients <- read.csv(file.path(data_dir, "clean_appendicitics.csv"),
                     na.strings = c("", "NA"), strip.white = TRUE)
diagnoses <- c("no appendicitis", "appendicitis")
patients$Diagnosis <- factor(tolower(trimws(patients$Diagnosis)), levels = diagnoses)
exclude <- c("Management", "Severity", "US_Number", "Length_of_Stay") # remove other diagnosis columns
patients <- patients[!is.na(patients$Diagnosis), !names(patients) %in% exclude]

# Split 75 25 
set.seed(489)
test_rows <- unlist(lapply(split(seq_len(nrow(patients)), patients$Diagnosis),
                          function(rows) sample(rows, round(0.25 * length(rows)))))
train <- patients[-test_rows, ]
test <- patients[sort(test_rows), ]

# factor our columns
for (column in names(train)[vapply(train, is.character, logical(1))]) {
  train[[column]] <- factor(train[[column]])
  test[[column]] <- factor(test[[column]], levels = levels(train[[column]]))
}
predictors <- setdiff(names(train), "Diagnosis")

# cart 
cart_control <- rpart.control(cp = 0, xval = 10)
boost_control <- rpart.control(maxdepth = 2) # adaboost control
# also set up for pruning
prune_cart <- function(tree) {
  best_row <- which.min(tree$cptable[, "xerror"])
  prune(tree, cp = tree$cptable[best_row, "CP"])
}

# Compare the three models on the same 10 cv
set.seed(123)
num_folds <- 10
folds <- integer(nrow(train))
for (rows in split(seq_len(nrow(train)), train$Diagnosis)) {
  folds[rows] <- sample(rep(seq_len(num_folds), length.out = length(rows)))
}

model_names <- c("CART", "rf", "AdaBoost") # so we set up the normal cart, random forest and adaboost
cv_predictions <- matrix(NA_character_, nrow(train), length(model_names),
                         dimnames = list(NULL, model_names))
fold_accuracy <- matrix(NA_real_, num_folds, length(model_names),
                        dimnames = list(NULL, model_names))

for (model in model_names) {
  for (fold in seq_len(num_folds)) {
    held_out <- folds == fold
    fold_train <- train[!held_out, ]
    fold_test <- train[held_out, predictors, drop = FALSE]

    predicted <- switch(model,
      CART = {
        cart <- rpart(Diagnosis ~ ., data = fold_train, method = "class", control = cart_control)
        predict(prune_cart(cart), fold_test, type = "class")
      },
      rf = {
        forest <- randomForest(Diagnosis ~ ., data = fold_train, ntree = 500)
        predict(forest, fold_test)
      },
      AdaBoost = {
        boost <- adabag::boosting(Diagnosis ~ ., data = fold_train, control = boost_control)
        predict(boost, fold_test)$class
      }
    )
    cv_predictions[held_out, model] <- as.character(predicted)
    fold_accuracy[fold, model] <- mean(predicted == train$Diagnosis[held_out])
  }
}

cat(sprintf("Training patients: %d | Test patients: %d\n", nrow(train), nrow(test)))
cv_accuracy <- colMeans(cv_predictions == train$Diagnosis)
print(data.frame(CV_Accuracy_Percent = round(100 * cv_accuracy, 2)))
for (model in model_names) {
  cat("\n", model, " cross-validation confusion matrix\n", sep = "")
  print(table(Actual = train$Diagnosis,
              Predicted = factor(cv_predictions[, model], levels = diagnoses)))
}

# Refit the CV winner and evaluate it on the test set.
winner <- names(which.max(cv_accuracy))
cat("\nBest model:", winner, "\n")

set.seed(123)
test_predictors <- test[, predictors, drop = FALSE]
test_pred <- switch(winner,
  CART = {
    full_cart <- rpart(Diagnosis ~ ., data = train, method = "class", control = cart_control)
    cart_model <- prune_cart(full_cart)
    predict(cart_model, test_predictors, type = "class")
  },
  rf = {
    forest <- randomForest(Diagnosis ~ ., data = train, ntree = 500)
    predict(forest, test_predictors)
  },
  AdaBoost = {
    boost <- adabag::boosting(Diagnosis ~ ., data = train, control = boost_control)
    predict(boost, test_predictors)$class
  }
)

test_confusion <- table(Actual = test$Diagnosis, Predicted = factor(test_pred, levels = diagnoses))
print(test_confusion)
test_metrics <- c(
  Accuracy = mean(test_pred == test$Diagnosis),
  Sensitivity = test_confusion[2, 2] / sum(test_confusion[2, ]),
  Specificity = test_confusion[1, 1] / sum(test_confusion[1, ])
)
cat("\nTest-set metrics (percent)\n")
print(round(100 * test_metrics, 1))

# Fit CART on the training set for its plots if another model won.
if (winner != "CART") {
  full_cart <- rpart(Diagnosis ~ ., data = train, method = "class", control = cart_control)
  cart_model <- prune_cart(full_cart)
}

# Pruned CART tree
png(file.path(results_dir, "appendicitis_cart_tree.png"),
    width = 9, height = 5, units = "in", res = 200)
rpart.plot(cart_model, type = 2, extra = 104, main = "CART for appendicitis diagnosis")
invisible(dev.off())

# Training cross-validation error by tree size.
cp <- as.data.frame(full_cart$cptable)
selected <- cp[which.min(cp$xerror), , drop = FALSE]
pruning_plot <- ggplot(cp, aes(nsplit + 1, xerror)) +
  geom_line(color = "grey45") +
  geom_errorbar(aes(ymin = xerror - xstd, ymax = xerror + xstd), width = 0.25) +
  geom_point() +
  labs(title = "Choosing the CART tree size",
       x = "Terminal nodes", y = "Relative cross-validation error") +
  theme_bw()
ggsave(file.path(results_dir, "appendicitis_cart_pruning.png"), pruning_plot,
       width = 7, height = 4, dpi = 200)


# Compare accuracy across folds 
accuracy_data <- as.data.frame(as.table(fold_accuracy), responseName = "Accuracy")
names(accuracy_data)[1:2] <- c("Fold", "Model")

# Show the winning model's correct and incorrect test predictions
confusion_plot <- ggplot(as.data.frame(test_confusion), aes(Predicted, Actual)) +
  geom_tile(aes(fill = Actual == Predicted), color = "white", linewidth = 1) +
  geom_text(aes(label = Freq), size = 6) +
  scale_fill_manual(values = c("TRUE" = "#2c5657", "FALSE" = "#dc31c8")) +
  scale_y_discrete(limits = rev(diagnoses)) +
  coord_equal() +
  labs(title = paste(winner, "test-set confusion matrix"), x = "Predicted diagnosis", y = "Recorded diagnosis") +
  theme_bw() +
  theme(panel.grid = element_blank())
ggsave(file.path(results_dir, "appendicitis_test_confusion.png"),confusion_plot, width = 6.5, height = 4.8, dpi = 200)
