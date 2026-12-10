#!/usr/bin/env bash
n=${#DSH_LITELLM_API_KEY}
if [ "$DSH_LITELLM_API_KEY" = "scripts/model-check.sh" ]; then v=YES; else v=no; fi
echo "STUB model-check: key len=$n key_is_the_second_line=$v"
