# camerr.sh <driver log> [lines] : distinct driver errors, config noise removed
grep -aE "ERROR|FATAL" "$1" | grep -avE "ConfigProvider|Cannot find tag|property_get" | cut -c1-${3:-300} | awk '{k=$0; sub(/^.{33}/,"",k); gsub(/0x[0-9a-f]+|[0-9]+/,"#",k); c[k]++; if(c[k]==1){o[++n]=k; f[k]=$0}} END{for(i=1;i<=n;i++) print c[o[i]]"x "f[o[i]]}' | head -${2:-60}
