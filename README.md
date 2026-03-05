# bootgraph
This Python script turns a dmesg output into a SVG graphic that shows which  functions take how much time. 
You can view SVG graphics with various programs, including Inkscape, The Gimp and Firefox.

# Required configuration
CONFIG_PRINTK_TIME=y  
CONFIG_PRINTK_CALLER=n

cmdline should include "initcall_debug=1"

The log format is as follows (containing "calling" and "initcall")
```
[    1.304643] swapper/0: calling  proto_init+0x0/0x24 @ 1
[    1.305346] swapper/0: initcall proto_init+0x0/0x24 returned 0 after 0 usecs
[    1.306286] swapper/0: calling  net_dev_init+0x0/0x230 @ 1
[    1.307297] swapper/0: initcall net_dev_init+0x0/0x230 returned 0 after 0 usecs
```

# usage
```python
python3 bootgraph.py dmesg.log > out.svg
```

# example 
<img width="330" height="346" alt="image" src="https://github.com/user-attachments/assets/9459e775-ddcd-45b7-9e2b-04033dbe3c29" />

# reference
kernel/scripts/bootgraph.pl
