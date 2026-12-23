f=$1; echo "$(basename $f) PASS $(grep -cE '^[a-z][a-z ]{10} +PASS' $f) FAIL $(grep -cE '^[a-z][a-z ]{10} +FAIL' $f): $(grep -E '^[a-z][a-z ]{10} +FAIL' $f | cut -c1-11 | tr -s ' ' | tr '\n' ',')"
