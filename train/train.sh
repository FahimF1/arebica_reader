#!/bin/bash
# STEP 5. Training: the model guesses a line, sees the right answer, and shifts itself a little. Repeat.
#   bash train.sh LINES_FOLDER START.traineddata STEPS OUT.traineddata
# Start from script/Arabic in https://github.com/tesseract-ocr/tessdata_best, then from your own last checkpoint.
# Needs a Tesseract 5 build with the training tools (lstmtraining, combine_tessdata).
set -e
LINES=$1; START=$2; STEPS=$3; OUT=$4; W=$(mktemp -d)
cat > "$W/pack" <<'CFG'
file_type                   .bl
textord_fast_pitch_test	T
tessedit_zero_rejection T
tessedit_minimal_rejection F
tessedit_write_rep_codes F
edges_children_fix F
edges_childarea 0.65
edges_boxarea 0.9
tessedit_train_line_recognizer T
textord_no_rejects T
tessedit_init_config_only T
CFG
for p in "$LINES"/*.png; do                                   # pack each picture with its answer
  tesseract "$p" "${p%.png}" --psm 13 -l "$(basename "$START" .traineddata)" --tessdata-dir "$(dirname "$START")" "$W/pack" >/dev/null 2>&1
done
find "$(cd "$LINES" && pwd)" -name "*.lstmf" > "$W/list"; echo "$(wc -l < "$W/list") lines packed"
combine_tessdata -e "$START" "$W/start.lstm"
lstmtraining --continue_from "$W/start.lstm" --traineddata "$START" --train_listfile "$W/list" \
  --model_output "$W/ck" --learning_rate 0.0005 --max_iterations "$STEPS"
lstmtraining --stop_training --convert_to_int --continue_from "$W/ck_checkpoint" --traineddata "$START" --model_output "$W/full.traineddata"
# Drop the Arabic dictionaries: they pull Bosnian words towards Arabic ones.
combine_tessdata -u "$W/full.traineddata" "$W/a."; rm -f "$W"/a.lstm-*-dawg; combine_tessdata "$W/a."
mv "$W/a.traineddata" "$OUT"; ls -la "$OUT"
