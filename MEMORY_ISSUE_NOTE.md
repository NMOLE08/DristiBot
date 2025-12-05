# Memory-Efficient Data Retraining Note

The data has been successfully reprocessed with 4-emotion labels (Boredom, Confusion, Engagement, Frustration).

However, training encountered a **memory error** - it tried to load 861 MB of test data at once, which exceeded available RAM.

## Solutions

### Option 1: Train without Test SetLoad only training and validation data during training. Evaluate on test set separately after training completes.

### Option 2: Train on a subset of the data
Use fewer samples from each split to reduce memory usage.

### Option 3: Use batch-based data loading
Implement a data generator that loads data in smaller batches instead of all at once.

## Recommended Action

**Train with only Train and Validation data** for now. You can evaluate the test set manually after training completes, or just use validation metrics to assess model performance.

The model will learn from the training data and use validation data for early stopping and performance monitoring.
