"""
Installer: Create Sale Invoice screen.
Run from the project root (the folder that has main.py):
    python install_create_invoice.py
"""
import base64, os, shutil, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
VIEWS = os.path.join(ROOT, "ui", "views")
VIEW = os.path.join(VIEWS, "sale_invoice_view.py")
PAGE = os.path.join(VIEWS, "sale_invoice_create_page.py")

PAGE_B64 = """
IiIiCkNyZWF0ZSBTYWxlIEludm9pY2Ugc2NyZWVuIC0gc2FtZSBsYXlvdXQgYXMgdGhlIHJlZmVyZW5jZSB3ZWIgRVJQIHNjcmVl
bi4KCiAgQ3VzdG9tZXIgfCBEYXRlIHwgRHVlIERhdGUKICBEZXNjcmlwdGlvbiB8IEl0ZW0gU2NhbiBCeSBCYXJjb2RlCiAgU2hv
dyBQcmV2aW91cyBCYWxhbmNlIChObyAvIFllcykKICBbQWRkIFJvd10gW1NhdmUgSW52b2ljZV0gW0NhbmNlbF0KICBJVEVNIHwg
UVRZIHwgUkFURSB8IElURU0gRElTQ09VTlQgfCBJVEVNIFRBWCB8IEFNT1VOVCB8IEFDVElPTgogIFNVQiBUT1RBTCAvIEdSQU5E
IERJU0NPVU5UIC8gR1JBTkQgVE9UQUwKCkl0ZW0gZGlzY291bnQgYW5kIGl0ZW0gdGF4IGFyZSBwZXJjZW50YWdlcywgZ3JhbmQg
ZGlzY291bnQgaXMgYW4gYW1vdW50IChQS1IpLgpTYXZpbmcgb25seSBjcmVhdGVzIHRoZSBzYWxlcyBvcmRlciB0aHJvdWdoIFNh
bGVzU2VydmljZS5jcmVhdGVfb3JkZXI7IHRoZQpWZXJpZnkgLT4gQXBwcm92ZSAtPiBDb25maXJtIHN0ZXBzIGFyZSBkb25lIGJ5
IFNhbGVJbnZvaWNlVmlldyBhcyBiZWZvcmUuCiIiIgoKZnJvbSBkZWNpbWFsIGltcG9ydCBEZWNpbWFsLCBST1VORF9IQUxGX1VQ
CmZyb20gdHlwaW5nIGltcG9ydCBBbnksIERpY3QsIExpc3QsIE9wdGlvbmFsCgpmcm9tIFB5U2lkZTYuUXRDb3JlIGltcG9ydCBR
RGF0ZSwgUXQsIFNpZ25hbApmcm9tIFB5U2lkZTYuUXRHdWkgaW1wb3J0IFFLZXlTZXF1ZW5jZSwgUVNob3J0Y3V0CmZyb20gUHlT
aWRlNi5RdFdpZGdldHMgaW1wb3J0ICgKICAgIFFBYnN0cmFjdEl0ZW1WaWV3LCBRQWJzdHJhY3RTcGluQm94LCBRQ2hlY2tCb3gs
IFFEYXRlRWRpdCwgUURvdWJsZVNwaW5Cb3gsCiAgICBRRnJhbWUsIFFHcmlkTGF5b3V0LCBRSEJveExheW91dCwgUUhlYWRlclZp
ZXcsIFFMYWJlbCwgUUxpbmVFZGl0LAogICAgUU1lc3NhZ2VCb3gsIFFQdXNoQnV0dG9uLCBRU2Nyb2xsQXJlYSwgUVNwaW5Cb3gs
IFFUYWJsZVdpZGdldCwKICAgIFFWQm94TGF5b3V0LCBRV2lkZ2V0LAopCgpmcm9tIHNlcnZpY2VzLmN1c3RvbWVyX3NlcnZpY2Ug
aW1wb3J0IEN1c3RvbWVyU2VydmljZQpmcm9tIHNlcnZpY2VzLnNhbGVzX3NlcnZpY2UgaW1wb3J0IFNhbGVzU2VydmljZQpmcm9t
IHVpLnZpZXdzLnJlcG9ydF9jb21tb24gaW1wb3J0IFJlcG9ydFBhZ2UKClRXTyA9IERlY2ltYWwoIjAuMDEiKQpCTFVFID0gIiMx
RjdCQkYiCkdSRUVOID0gIiM0QTlBMTIiCk9SQU5HRSA9ICIjRUE2QjNGIgpJTksgPSAiIzIyMjIyMiIKTElORSA9ICIjRDNEOERF
IgpHUkFZQk9YID0gIiNFNEU0RTQiCgpJTlBVVF9RU1MgPSBmIiIiClFMaW5lRWRpdCwgUUNvbWJvQm94LCBRRGF0ZUVkaXQsIFFE
b3VibGVTcGluQm94LCBRU3BpbkJveCB7ewogICAgYmFja2dyb3VuZDogI0ZGRkZGRjsgY29sb3I6IHtJTkt9OyBib3JkZXI6IDFw
eCBzb2xpZCB7TElORX07CiAgICBib3JkZXItcmFkaXVzOiAzcHg7IHBhZGRpbmc6IDdweCAxMHB4OyBmb250LXNpemU6IDE0cHg7
IG1pbi1oZWlnaHQ6IDI0cHg7IH19ClFMaW5lRWRpdDpmb2N1cywgUUNvbWJvQm94OmZvY3VzLCBRRGF0ZUVkaXQ6Zm9jdXMsClFE
b3VibGVTcGluQm94OmZvY3VzLCBRU3BpbkJveDpmb2N1cyB7eyBib3JkZXI6IDFweCBzb2xpZCB7QkxVRX07IH19ClFMaW5lRWRp
dDpyZWFkLW9ubHkge3sgYmFja2dyb3VuZDogI0VFRjBGMzsgY29sb3I6ICM1NTU1NTU7IH19ClFDb21ib0JveCBRQWJzdHJhY3RJ
dGVtVmlldyB7eyBiYWNrZ3JvdW5kOiAjRkZGRkZGOyBjb2xvcjoge0lOS307CiAgICBzZWxlY3Rpb24tYmFja2dyb3VuZC1jb2xv
cjogI0RDRUJGNzsgc2VsZWN0aW9uLWNvbG9yOiB7SU5LfTsgfX0KIiIiCgoKZGVmIF9kKHYpIC0+IERlY2ltYWw6CiAgICByZXR1
cm4gRGVjaW1hbChzdHIodiBvciAwKSkucXVhbnRpemUoVFdPLCByb3VuZGluZz1ST1VORF9IQUxGX1VQKQoKCmRlZiBfbW9uZXko
dikgLT4gc3RyOgogICAgcmV0dXJuIGYie19kKHYpOiwuMmZ9IgoKCmRlZiBfbGFiZWwodGV4dDogc3RyLCBjc3M6IHN0cikgLT4g
UUxhYmVsOgogICAgbCA9IFFMYWJlbCh0ZXh0KQogICAgbC5zZXRTdHlsZVNoZWV0KGYiYmFja2dyb3VuZDogdHJhbnNwYXJlbnQ7
IHtjc3N9IikKICAgIHJldHVybiBsCgoKZGVmIF9ibHVlKHRleHQ6IHN0cikgLT4gUUxhYmVsOgogICAgcmV0dXJuIF9sYWJlbCh0
ZXh0LCBmImNvbG9yOiB7QkxVRX07IGZvbnQtc2l6ZTogMTRweDsiKQoKCmRlZiBfYnRuKHRleHQ6IHN0ciwgYmc6IHN0ciwgZmc6
IHN0ciwgaG92ZXI6IHN0ciwgdzogaW50KSAtPiBRUHVzaEJ1dHRvbjoKICAgIGIgPSBRUHVzaEJ1dHRvbih0ZXh0KQogICAgYi5z
ZXRDdXJzb3IoUXQuQ3Vyc29yU2hhcGUuUG9pbnRpbmdIYW5kQ3Vyc29yKQogICAgYi5zZXRGaXhlZFNpemUodywgNDIpCiAgICBi
LnNldFN0eWxlU2hlZXQoCiAgICAgICAgZiJRUHVzaEJ1dHRvbiB7eyBiYWNrZ3JvdW5kOiB7Ymd9OyBjb2xvcjoge2ZnfTsgYm9y
ZGVyOiBub25lOyBib3JkZXItcmFkaXVzOiAzcHg7IgogICAgICAgIGYiIGZvbnQtc2l6ZTogMTRweDsgZm9udC13ZWlnaHQ6IDYw
MDsgfX0gUVB1c2hCdXR0b246aG92ZXIge3sgYmFja2dyb3VuZDoge2hvdmVyfTsgfX0iCiAgICAgICAgIiBRUHVzaEJ1dHRvbjpk
aXNhYmxlZCB7IGJhY2tncm91bmQ6ICNGM0Y0RjY7IGNvbG9yOiAjOUNBM0FGOyB9IikKICAgIHJldHVybiBiCgoKY2xhc3MgU2Fs
ZUludm9pY2VDcmVhdGVQYWdlKFFXaWRnZXQpOgogICAgc2F2ZWQgPSBTaWduYWwoaW50KSAgICAgICMgbmV3IHNhbGVzIG9yZGVy
IGlkCiAgICBjYW5jZWxsZWQgPSBTaWduYWwoKQoKICAgIENfSVRFTSwgQ19RVFksIENfUkFURSwgQ19ESVNDLCBDX1RBWCwgQ19B
TVQsIENfREVMID0gcmFuZ2UoNykKCiAgICBkZWYgX19pbml0X18oc2VsZiwgcGFyZW50PU5vbmUpOgogICAgICAgIHN1cGVyKCku
X19pbml0X18ocGFyZW50KQogICAgICAgIHNlbGYuc2V0T2JqZWN0TmFtZSgiY3JlYXRlUGFnZSIpCiAgICAgICAgc2VsZi5jdXN0
b21lcnM6IExpc3RbRGljdFtzdHIsIEFueV1dID0gW10KICAgICAgICBzZWxmLnByb2R1Y3RzOiBMaXN0W0RpY3Rbc3RyLCBBbnld
XSA9IFtdCiAgICAgICAgc2VsZi5fcm93czogTGlzdFtEaWN0W3N0ciwgQW55XV0gPSBbXQogICAgICAgIHNlbGYuX2JhbGFuY2U6
IE9wdGlvbmFsW0RlY2ltYWxdID0gTm9uZQogICAgICAgIHNlbGYuX2J1aWxkKCkKICAgICAgICBRU2hvcnRjdXQoUUtleVNlcXVl
bmNlKCJDdHJsK1MiKSwgc2VsZiwgYWN0aXZhdGVkPXNlbGYuX3NhdmUpCgogICAgIyA9PT09PT09PT09PT09PT09PT09PT09PT09
PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09IGxheW91dAogICAgZGVmIF9idWlsZChzZWxmKToKICAgICAg
ICBvdXRlciA9IFFWQm94TGF5b3V0KHNlbGYpCiAgICAgICAgb3V0ZXIuc2V0Q29udGVudHNNYXJnaW5zKDAsIDAsIDAsIDApCiAg
ICAgICAgc2Nyb2xsID0gUVNjcm9sbEFyZWEoKQogICAgICAgIHNjcm9sbC5zZXRXaWRnZXRSZXNpemFibGUoVHJ1ZSkKICAgICAg
ICBzY3JvbGwuc2V0RnJhbWVTaGFwZShRRnJhbWUuU2hhcGUuTm9GcmFtZSkKICAgICAgICBzY3JvbGwuc2V0U3R5bGVTaGVldCgi
UVNjcm9sbEFyZWEgeyBiYWNrZ3JvdW5kOiB0cmFuc3BhcmVudDsgYm9yZGVyOiBub25lOyB9IikKICAgICAgICBvdXRlci5hZGRX
aWRnZXQoc2Nyb2xsKQoKICAgICAgICBjYXJkID0gUUZyYW1lKCkKICAgICAgICBjYXJkLnNldE9iamVjdE5hbWUoImludm9pY2VD
YXJkIikKICAgICAgICBjYXJkLnNldFN0eWxlU2hlZXQoIlFGcmFtZSNpbnZvaWNlQ2FyZCB7IGJhY2tncm91bmQ6ICNGRkZGRkY7
IGJvcmRlcjogMXB4IHNvbGlkICNEOUU5RTI7IgogICAgICAgICAgICAgICAgICAgICAgICAgICAiIGJvcmRlci1yYWRpdXM6IDEw
cHg7IH0iKQogICAgICAgIHNjcm9sbC5zZXRXaWRnZXQoY2FyZCkKICAgICAgICBsYXkgPSBRVkJveExheW91dChjYXJkKQogICAg
ICAgIGxheS5zZXRDb250ZW50c01hcmdpbnMoMjgsIDIyLCAyOCwgMjQpCiAgICAgICAgbGF5LnNldFNwYWNpbmcoMTYpCgogICAg
ICAgICMgLS0tLSByb3cgMTogQ3VzdG9tZXIgfCBEYXRlIHwgRHVlIERhdGUKICAgICAgICBnMSA9IFFHcmlkTGF5b3V0KCkKICAg
ICAgICBnMS5zZXRIb3Jpem9udGFsU3BhY2luZygzMCkKICAgICAgICBnMS5zZXRWZXJ0aWNhbFNwYWNpbmcoOCkKICAgICAgICBn
MS5hZGRXaWRnZXQoX2JsdWUoIkN1c3RvbWVyIiksIDAsIDApCiAgICAgICAgZzEuYWRkV2lkZ2V0KF9ibHVlKCJEYXRlIiksIDAs
IDEpCiAgICAgICAgZzEuYWRkV2lkZ2V0KF9ibHVlKCJEdWUgRGF0ZSIpLCAwLCAyKQoKICAgICAgICBzZWxmLmNtYl9jdXN0b21l
ciA9IFJlcG9ydFBhZ2Uuc2VhcmNoYWJsZV9jb21ibygiLS0gU2VsZWN0IEN1c3RvbWVyIC0tIiwgW10pCiAgICAgICAgc2VsZi5j
bWJfY3VzdG9tZXIuc2V0U3R5bGVTaGVldChJTlBVVF9RU1MpCiAgICAgICAgc2VsZi5jbWJfY3VzdG9tZXIuY3VycmVudEluZGV4
Q2hhbmdlZC5jb25uZWN0KHNlbGYuX29uX2N1c3RvbWVyKQogICAgICAgIHNlbGYuY21iX2N1c3RvbWVyLmFjdGl2YXRlZC5jb25u
ZWN0KHNlbGYuX29uX2N1c3RvbWVyKQogICAgICAgIGcxLmFkZFdpZGdldChzZWxmLmNtYl9jdXN0b21lciwgMSwgMCkKCiAgICAg
ICAgc2VsZi5kdF9kYXRlID0gUURhdGVFZGl0KFFEYXRlLmN1cnJlbnREYXRlKCkpCiAgICAgICAgc2VsZi5kdF9kYXRlLnNldENh
bGVuZGFyUG9wdXAoVHJ1ZSkKICAgICAgICBzZWxmLmR0X2RhdGUuc2V0RGlzcGxheUZvcm1hdCgiTU0vZGQveXl5eSIpCiAgICAg
ICAgc2VsZi5kdF9kYXRlLnNldFN0eWxlU2hlZXQoSU5QVVRfUVNTKQogICAgICAgIGcxLmFkZFdpZGdldChzZWxmLmR0X2RhdGUs
IDEsIDEpCgogICAgICAgIHNlbGYuZHRfZHVlID0gUURhdGVFZGl0KCkKICAgICAgICBzZWxmLmR0X2R1ZS5zZXRDYWxlbmRhclBv
cHVwKFRydWUpCiAgICAgICAgc2VsZi5kdF9kdWUuc2V0RGlzcGxheUZvcm1hdCgiTU0vZGQveXl5eSIpCiAgICAgICAgc2VsZi5k
dF9kdWUuc2V0TWluaW11bURhdGUoUURhdGUoMjAwMCwgMSwgMSkpCiAgICAgICAgc2VsZi5kdF9kdWUuc2V0U3BlY2lhbFZhbHVl
VGV4dCgibW0vZGQveXl5eSIpCiAgICAgICAgc2VsZi5kdF9kdWUuc2V0RGF0ZShzZWxmLmR0X2R1ZS5taW5pbXVtRGF0ZSgpKSAg
ICAgICMgZW1wdHkgPSBubyBkdWUgZGF0ZQogICAgICAgIHNlbGYuZHRfZHVlLnNldFN0eWxlU2hlZXQoSU5QVVRfUVNTKQogICAg
ICAgIGcxLmFkZFdpZGdldChzZWxmLmR0X2R1ZSwgMSwgMikKICAgICAgICBmb3IgYyBpbiByYW5nZSgzKToKICAgICAgICAgICAg
ZzEuc2V0Q29sdW1uU3RyZXRjaChjLCAxKQogICAgICAgIGxheS5hZGRMYXlvdXQoZzEpCgogICAgICAgICMgLS0tLSByb3cgMjog
RGVzY3JpcHRpb24gfCBJdGVtIFNjYW4gQnkgQmFyY29kZQogICAgICAgIGcyID0gUUdyaWRMYXlvdXQoKQogICAgICAgIGcyLnNl
dEhvcml6b250YWxTcGFjaW5nKDMwKQogICAgICAgIGcyLnNldFZlcnRpY2FsU3BhY2luZyg4KQogICAgICAgIGcyLmFkZFdpZGdl
dChfYmx1ZSgiRGVzY3JpcHRpb24iKSwgMCwgMCkKICAgICAgICBnMi5hZGRXaWRnZXQoX2JsdWUoIkl0ZW0gU2NhbiBCeSBCYXJj
b2RlIiksIDAsIDEpCiAgICAgICAgc2VsZi50eHRfZGVzYyA9IFFMaW5lRWRpdCgpCiAgICAgICAgc2VsZi50eHRfZGVzYy5zZXRQ
bGFjZWhvbGRlclRleHQoIkVudGVyIERlc2NyaXB0aW9uLi4uIikKICAgICAgICBzZWxmLnR4dF9kZXNjLnNldFN0eWxlU2hlZXQo
SU5QVVRfUVNTKQogICAgICAgIGcyLmFkZFdpZGdldChzZWxmLnR4dF9kZXNjLCAxLCAwKQogICAgICAgIHNlbGYudHh0X3NjYW4g
PSBRTGluZUVkaXQoKQogICAgICAgIHNlbGYudHh0X3NjYW4uc2V0UGxhY2Vob2xkZXJUZXh0KCJTY2FuIEJhcmNvZGUgSGVyZS4u
LiIpCiAgICAgICAgc2VsZi50eHRfc2Nhbi5zZXRTdHlsZVNoZWV0KElOUFVUX1FTUykKICAgICAgICBzZWxmLnR4dF9zY2FuLnJl
dHVyblByZXNzZWQuY29ubmVjdChzZWxmLl9zY2FuKQogICAgICAgIGcyLmFkZFdpZGdldChzZWxmLnR4dF9zY2FuLCAxLCAxKQog
ICAgICAgIGcyLnNldENvbHVtblN0cmV0Y2goMCwgMSkKICAgICAgICBnMi5zZXRDb2x1bW5TdHJldGNoKDEsIDEpCiAgICAgICAg
bGF5LmFkZExheW91dChnMikKCiAgICAgICAgIyAtLS0tIHByZXZpb3VzIGJhbGFuY2UgdG9nZ2xlCiAgICAgICAgbGF5LmFkZFdp
ZGdldChfYmx1ZSgiU2hvdyBQcmV2aW91cyBCYWxhbmNlIikpCiAgICAgICAgc2VsZi5jaGtfYmFsYW5jZSA9IFFDaGVja0JveCgi
Tm8iKQogICAgICAgIHNlbGYuY2hrX2JhbGFuY2Uuc2V0U3R5bGVTaGVldCgKICAgICAgICAgICAgIlFDaGVja0JveCB7IGNvbG9y
OiAjRTExRDQ4OyBmb250LXNpemU6IDE0cHg7IHNwYWNpbmc6IDZweDsgYmFja2dyb3VuZDogdHJhbnNwYXJlbnQ7IH0iKQogICAg
ICAgIHNlbGYuY2hrX2JhbGFuY2UudG9nZ2xlZC5jb25uZWN0KHNlbGYuX29uX2JhbGFuY2VfdG9nZ2xlKQogICAgICAgIGxheS5h
ZGRXaWRnZXQoc2VsZi5jaGtfYmFsYW5jZSkKCiAgICAgICAgIyAtLS0tIGJ1dHRvbnMKICAgICAgICBiciA9IFFIQm94TGF5b3V0
KCkKICAgICAgICBici5zZXRTcGFjaW5nKDEyKQogICAgICAgIGJfYWRkID0gX2J0bigiQWRkIFJvdyIsIEJMVUUsICIjRkZGRkZG
IiwgIiMxNzY2OUYiLCAxMDgpCiAgICAgICAgYl9hZGQuY2xpY2tlZC5jb25uZWN0KGxhbWJkYSBfPUZhbHNlOiBzZWxmLl9hZGRf
cm93KCkpCiAgICAgICAgc2VsZi5idG5fc2F2ZSA9IF9idG4oIlNhdmUgSW52b2ljZSIsIEdSRUVOLCAiI0ZGRkZGRiIsICIjM0M3
RTBEIiwgMTMxKQogICAgICAgIHNlbGYuYnRuX3NhdmUuY2xpY2tlZC5jb25uZWN0KGxhbWJkYSBfPUZhbHNlOiBzZWxmLl9zYXZl
KCkpCiAgICAgICAgYl9jYW5jZWwgPSBfYnRuKCJDYW5jZWwiLCAiI0U1RTdFQiIsIElOSywgIiNEMUQ1REIiLCA5NSkKICAgICAg
ICBiX2NhbmNlbC5jbGlja2VkLmNvbm5lY3QobGFtYmRhIF89RmFsc2U6IHNlbGYuX2NhbmNlbCgpKQogICAgICAgIGJyLmFkZFdp
ZGdldChiX2FkZCkKICAgICAgICBici5hZGRXaWRnZXQoc2VsZi5idG5fc2F2ZSkKICAgICAgICBici5hZGRXaWRnZXQoYl9jYW5j
ZWwpCiAgICAgICAgYnIuYWRkU3RyZXRjaCgpCiAgICAgICAgbGF5LmFkZExheW91dChicikKCiAgICAgICAgIyAtLS0tIGl0ZW1z
IHRhYmxlCiAgICAgICAgc2VsZi50YmwgPSBRVGFibGVXaWRnZXQoMCwgNykKICAgICAgICBzZWxmLnRibC5zZXRIb3Jpem9udGFs
SGVhZGVyTGFiZWxzKAogICAgICAgICAgICBbIklURU0iLCAiUVRZIiwgIlJBVEUiLCAiSVRFTSBESVNDT1VOVCIsICJJVEVNIFRB
WCIsICJBTU9VTlQiLCAiQUNUSU9OIl0pCiAgICAgICAgc2VsZi50Ymwuc2V0RWRpdFRyaWdnZXJzKFFBYnN0cmFjdEl0ZW1WaWV3
LkVkaXRUcmlnZ2VyLk5vRWRpdFRyaWdnZXJzKQogICAgICAgIHNlbGYudGJsLnNldFNlbGVjdGlvbk1vZGUoUUFic3RyYWN0SXRl
bVZpZXcuU2VsZWN0aW9uTW9kZS5Ob1NlbGVjdGlvbikKICAgICAgICBzZWxmLnRibC5zZXRTaG93R3JpZChGYWxzZSkKICAgICAg
ICBzZWxmLnRibC5zZXRGb2N1c1BvbGljeShRdC5Gb2N1c1BvbGljeS5Ob0ZvY3VzKQogICAgICAgIHNlbGYudGJsLnZlcnRpY2Fs
SGVhZGVyKCkuc2V0VmlzaWJsZShGYWxzZSkKICAgICAgICBzZWxmLnRibC52ZXJ0aWNhbEhlYWRlcigpLnNldERlZmF1bHRTZWN0
aW9uU2l6ZSg1OCkKICAgICAgICBzZWxmLnRibC5zZXRNaW5pbXVtSGVpZ2h0KDE5MCkKICAgICAgICBzZWxmLnRibC5zZXRTdHls
ZVNoZWV0KAogICAgICAgICAgICAiUVRhYmxlV2lkZ2V0IHsgYmFja2dyb3VuZDogI0ZGRkZGRjsgYm9yZGVyOiBub25lOyB9Igog
ICAgICAgICAgICBmIlFIZWFkZXJWaWV3OjpzZWN0aW9uIHt7IGJhY2tncm91bmQ6ICNGRkZGRkY7IGNvbG9yOiB7SU5LfTsgZm9u
dC13ZWlnaHQ6IDgwMDsiCiAgICAgICAgICAgICIgZm9udC1zaXplOiAxMnB4OyBib3JkZXI6IG5vbmU7IGJvcmRlci1ib3R0b206
IDFweCBzb2xpZCAjRTVFN0VCOyIKICAgICAgICAgICAgIiBwYWRkaW5nOiAxMnB4IDhweDsgdGV4dC1hbGlnbjogbGVmdDsgfSIp
CiAgICAgICAgaCA9IHNlbGYudGJsLmhvcml6b250YWxIZWFkZXIoKQogICAgICAgIGguc2V0U3RyZXRjaExhc3RTZWN0aW9uKEZh
bHNlKQogICAgICAgIGguc2V0RGVmYXVsdEFsaWdubWVudChRdC5BbGlnbm1lbnRGbGFnLkFsaWduTGVmdCB8IFF0LkFsaWdubWVu
dEZsYWcuQWxpZ25WQ2VudGVyKQogICAgICAgIGguc2V0U2VjdGlvblJlc2l6ZU1vZGUoc2VsZi5DX0lURU0sIFFIZWFkZXJWaWV3
LlJlc2l6ZU1vZGUuU3RyZXRjaCkKICAgICAgICBmb3IgY29sLCB3IGluICgoc2VsZi5DX1FUWSwgMTAwKSwgKHNlbGYuQ19SQVRF
LCAxNDApLCAoc2VsZi5DX0RJU0MsIDE2MCksCiAgICAgICAgICAgICAgICAgICAgICAgKHNlbGYuQ19UQVgsIDE0MCksIChzZWxm
LkNfQU1ULCAxNzApLCAoc2VsZi5DX0RFTCwgMTIwKSk6CiAgICAgICAgICAgIGguc2V0U2VjdGlvblJlc2l6ZU1vZGUoY29sLCBR
SGVhZGVyVmlldy5SZXNpemVNb2RlLkZpeGVkKQogICAgICAgICAgICBzZWxmLnRibC5zZXRDb2x1bW5XaWR0aChjb2wsIHcpCiAg
ICAgICAgbGF5LmFkZFdpZGdldChzZWxmLnRibCkKCiAgICAgICAgc2VsZi5sYmxfd2FybiA9IF9sYWJlbCgiIiwgImNvbG9yOiAj
QjQ1MzA5OyBmb250LXNpemU6IDEycHg7IikKICAgICAgICBzZWxmLmxibF93YXJuLnNldFdvcmRXcmFwKFRydWUpCiAgICAgICAg
bGF5LmFkZFdpZGdldChzZWxmLmxibF93YXJuKQoKICAgICAgICAjIC0tLS0gdG90YWxzIGJsb2NrIChyaWdodCBhbGlnbmVkLCB1
bmRlciBBTU9VTlQgLyBBQ1RJT04pCiAgICAgICAgdG90ID0gUUdyaWRMYXlvdXQoKQogICAgICAgIHRvdC5zZXRIb3Jpem9udGFs
U3BhY2luZygyNCkKICAgICAgICB0b3Quc2V0VmVydGljYWxTcGFjaW5nKDE0KQoKICAgICAgICBkZWYga2V5KHRleHQpOgogICAg
ICAgICAgICBsID0gX2xhYmVsKHRleHQsIGYiY29sb3I6IHtJTkt9OyBmb250LXNpemU6IDEycHg7IGZvbnQtd2VpZ2h0OiA4MDA7
IikKICAgICAgICAgICAgbC5zZXRBbGlnbm1lbnQoUXQuQWxpZ25tZW50RmxhZy5BbGlnblJpZ2h0IHwgUXQuQWxpZ25tZW50Rmxh
Zy5BbGlnblZDZW50ZXIpCiAgICAgICAgICAgIHJldHVybiBsCgogICAgICAgIGRlZiBib3goZWRpdGFibGU9RmFsc2UpOgogICAg
ICAgICAgICBpZiBlZGl0YWJsZToKICAgICAgICAgICAgICAgIGIgPSBRRG91YmxlU3BpbkJveCgpCiAgICAgICAgICAgICAgICBi
LnNldFJhbmdlKDAsIDFfMDAwXzAwMF8wMDApCiAgICAgICAgICAgICAgICBiLnNldERlY2ltYWxzKDIpCiAgICAgICAgICAgICAg
ICBiLnNldEJ1dHRvblN5bWJvbHMoUUFic3RyYWN0U3BpbkJveC5CdXR0b25TeW1ib2xzLk5vQnV0dG9ucykKICAgICAgICAgICAg
ICAgIGIuc2V0R3JvdXBTZXBhcmF0b3JTaG93bihUcnVlKQogICAgICAgICAgICBlbHNlOgogICAgICAgICAgICAgICAgYiA9IFFM
aW5lRWRpdCgpCiAgICAgICAgICAgICAgICBiLnNldFJlYWRPbmx5KFRydWUpCiAgICAgICAgICAgIGIuc2V0Rml4ZWRXaWR0aCgx
NjApCiAgICAgICAgICAgIGIuc2V0Rml4ZWRIZWlnaHQoNDIpCiAgICAgICAgICAgIGIuc2V0U3R5bGVTaGVldCgKICAgICAgICAg
ICAgICAgIGYiYmFja2dyb3VuZDoge0dSQVlCT1h9OyBjb2xvcjoge0lOS307IGJvcmRlcjogMXB4IHNvbGlkICNDRkNGQ0Y7Igog
ICAgICAgICAgICAgICAgIiBib3JkZXItcmFkaXVzOiAzcHg7IHBhZGRpbmc6IDZweCAxMHB4OyBmb250LXNpemU6IDE0cHg7IGZv
bnQtd2VpZ2h0OiA3MDA7IikKICAgICAgICAgICAgcmV0dXJuIGIKCiAgICAgICAgc2VsZi5vdXRfc3ViID0gYm94KCkKICAgICAg
ICBzZWxmLnNwbl9ncmFuZF9kaXNjID0gYm94KFRydWUpCiAgICAgICAgc2VsZi5zcG5fZ3JhbmRfZGlzYy52YWx1ZUNoYW5nZWQu
Y29ubmVjdChzZWxmLl9yZWNhbGMpCiAgICAgICAgc2VsZi5vdXRfZ3JhbmQgPSBib3goKQogICAgICAgIHNlbGYub3V0X3ByZXYg
PSBib3goKQogICAgICAgIHNlbGYub3V0X25ldCA9IGJveCgpCiAgICAgICAgc2VsZi5rZXlfcHJldiwgc2VsZi5rZXlfbmV0ID0g
a2V5KCJQUkVWSU9VUyBCQUxBTkNFOiIpLCBrZXkoIk5FVCBSRUNFSVZBQkxFOiIpCiAgICAgICAgdG90LmFkZFdpZGdldChrZXko
IlNVQiBUT1RBTDoiKSwgMCwgMCkKICAgICAgICB0b3QuYWRkV2lkZ2V0KHNlbGYub3V0X3N1YiwgMCwgMSkKICAgICAgICB0b3Qu
YWRkV2lkZ2V0KGtleSgiR1JBTkQgRElTQ09VTlQ6IiksIDEsIDApCiAgICAgICAgdG90LmFkZFdpZGdldChzZWxmLnNwbl9ncmFu
ZF9kaXNjLCAxLCAxKQogICAgICAgIHRvdC5hZGRXaWRnZXQoa2V5KCJHUkFORCBUT1RBTDoiKSwgMiwgMCkKICAgICAgICB0b3Qu
YWRkV2lkZ2V0KHNlbGYub3V0X2dyYW5kLCAyLCAxKQogICAgICAgIHRvdC5hZGRXaWRnZXQoc2VsZi5rZXlfcHJldiwgMywgMCkK
ICAgICAgICB0b3QuYWRkV2lkZ2V0KHNlbGYub3V0X3ByZXYsIDMsIDEpCiAgICAgICAgdG90LmFkZFdpZGdldChzZWxmLmtleV9u
ZXQsIDQsIDApCiAgICAgICAgdG90LmFkZFdpZGdldChzZWxmLm91dF9uZXQsIDQsIDEpCiAgICAgICAgZm9yIHcgaW4gKHNlbGYu
a2V5X3ByZXYsIHNlbGYub3V0X3ByZXYsIHNlbGYua2V5X25ldCwgc2VsZi5vdXRfbmV0KToKICAgICAgICAgICAgdy5oaWRlKCkK
ICAgICAgICB3cmFwID0gUUhCb3hMYXlvdXQoKQogICAgICAgIHdyYXAuYWRkU3RyZXRjaCgpCiAgICAgICAgd3JhcC5hZGRMYXlv
dXQodG90KQogICAgICAgIHdyYXAuYWRkU3BhY2luZygxNDApCiAgICAgICAgbGF5LmFkZExheW91dCh3cmFwKQogICAgICAgIGxh
eS5hZGRTdHJldGNoKCkKCiAgICAjID09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09
PT09PT09PT0gb3BlbmluZwogICAgZGVmIHN0YXJ0X25ldyhzZWxmKToKICAgICAgICAiIiJDYWxsIGV2ZXJ5IHRpbWUgdGhlIHNj
cmVlbiBpcyBvcGVuZWQ6IGZyZXNoIGRhdGEsIGVtcHR5IGZvcm0uIiIiCiAgICAgICAgc2VsZi5jdXN0b21lcnMgPSBTYWxlc1Nl
cnZpY2UuZ2V0X2N1c3RvbWVycygpCiAgICAgICAgc2VsZi5wcm9kdWN0cyA9IFNhbGVzU2VydmljZS5nZXRfcHJvZHVjdHMoKQog
ICAgICAgIFJlcG9ydFBhZ2UuZmlsbF9zZWFyY2hhYmxlKAogICAgICAgICAgICBzZWxmLmNtYl9jdXN0b21lciwgIi0tIFNlbGVj
dCBDdXN0b21lciAtLSIsCiAgICAgICAgICAgIFsoZiJ7Y1snbmFtZSddfSAgKHtjWydjb2RlJ119KSIsIGNbImlkIl0pIGZvciBj
IGluIHNlbGYuY3VzdG9tZXJzXSkKICAgICAgICBzZWxmLmR0X2RhdGUuc2V0RGF0ZShRRGF0ZS5jdXJyZW50RGF0ZSgpKQogICAg
ICAgIHNlbGYuZHRfZHVlLnNldERhdGUoc2VsZi5kdF9kdWUubWluaW11bURhdGUoKSkKICAgICAgICBzZWxmLnR4dF9kZXNjLmNs
ZWFyKCkKICAgICAgICBzZWxmLnR4dF9zY2FuLmNsZWFyKCkKICAgICAgICBzZWxmLnNwbl9ncmFuZF9kaXNjLnNldFZhbHVlKDAp
CiAgICAgICAgc2VsZi5jaGtfYmFsYW5jZS5zZXRDaGVja2VkKEZhbHNlKQogICAgICAgIHNlbGYudGJsLnNldFJvd0NvdW50KDAp
CiAgICAgICAgc2VsZi5fcm93cy5jbGVhcigpCiAgICAgICAgc2VsZi5fYmFsYW5jZSA9IE5vbmUKICAgICAgICBpZiBzZWxmLnBy
b2R1Y3RzOgogICAgICAgICAgICBzZWxmLl9hZGRfcm93KCkKICAgICAgICBzZWxmLl9yZWNhbGMoKQogICAgICAgIHNlbGYuY21i
X2N1c3RvbWVyLnNldEZvY3VzKCkKCiAgICBkZWYgaXNfZGlydHkoc2VsZikgLT4gYm9vbDoKICAgICAgICByZXR1cm4gKFJlcG9y
dFBhZ2UucGlja2VkX2RhdGEoc2VsZi5jbWJfY3VzdG9tZXIpIGlzIG5vdCBOb25lCiAgICAgICAgICAgICAgICBvciBhbnkoclsi
Y21iIl0uY3VycmVudEluZGV4KCkgPiAwIGZvciByIGluIHNlbGYuX3Jvd3MpKQoKICAgICMgPT09PT09PT09PT09PT09PT09PT09
PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09IGN1c3RvbWVyCiAgICBkZWYgX29uX2N1c3RvbWVyKHNlbGYs
ICpfKToKICAgICAgICBjaWQgPSBSZXBvcnRQYWdlLnBpY2tlZF9kYXRhKHNlbGYuY21iX2N1c3RvbWVyKQogICAgICAgIHNlbGYu
X2JhbGFuY2UgPSBOb25lCiAgICAgICAgaWYgY2lkIGlzIG5vdCBOb25lOgogICAgICAgICAgICB0cnk6CiAgICAgICAgICAgICAg
ICBpbmZvID0gQ3VzdG9tZXJTZXJ2aWNlLmdldF9jdXN0b21lcl9ieV9pZChjaWQpIG9yIHt9CiAgICAgICAgICAgICAgICBzZWxm
Ll9iYWxhbmNlID0gX2QoaW5mby5nZXQoImN1cnJlbnRfYmFsYW5jZSIsIDApKQogICAgICAgICAgICBleGNlcHQgRXhjZXB0aW9u
OgogICAgICAgICAgICAgICAgc2VsZi5fYmFsYW5jZSA9IE5vbmUKICAgICAgICBzZWxmLl9yZWNhbGMoKQoKICAgIGRlZiBfb25f
YmFsYW5jZV90b2dnbGUoc2VsZiwgb246IGJvb2wpOgogICAgICAgIHNlbGYuY2hrX2JhbGFuY2Uuc2V0VGV4dCgiWWVzIiBpZiBv
biBlbHNlICJObyIpCiAgICAgICAgZm9yIHcgaW4gKHNlbGYua2V5X3ByZXYsIHNlbGYub3V0X3ByZXYsIHNlbGYua2V5X25ldCwg
c2VsZi5vdXRfbmV0KToKICAgICAgICAgICAgdy5zZXRWaXNpYmxlKG9uKQogICAgICAgIHNlbGYuX3JlY2FsYygpCgogICAgIyA9
PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09IHJvd3MKICAgIEBz
dGF0aWNtZXRob2QKICAgIGRlZiBfY2VsbCh3OiBRV2lkZ2V0KSAtPiBRV2lkZ2V0OgogICAgICAgIGJveCA9IFFXaWRnZXQoKQog
ICAgICAgIGJveC5zZXRTdHlsZVNoZWV0KCJiYWNrZ3JvdW5kOiB0cmFuc3BhcmVudDsiKQogICAgICAgIGwgPSBRSEJveExheW91
dChib3gpCiAgICAgICAgbC5zZXRDb250ZW50c01hcmdpbnMoNCwgNSwgMTIsIDUpCiAgICAgICAgbC5hZGRXaWRnZXQodykKICAg
ICAgICByZXR1cm4gYm94CgogICAgQHN0YXRpY21ldGhvZAogICAgZGVmIF9udW0oYm94KToKICAgICAgICBib3guc2V0QnV0dG9u
U3ltYm9scyhRQWJzdHJhY3RTcGluQm94LkJ1dHRvblN5bWJvbHMuTm9CdXR0b25zKQogICAgICAgIGJveC5zZXRBbGlnbm1lbnQo
UXQuQWxpZ25tZW50RmxhZy5BbGlnbkxlZnQgfCBRdC5BbGlnbm1lbnRGbGFnLkFsaWduVkNlbnRlcikKICAgICAgICBib3guc2V0
U3R5bGVTaGVldChJTlBVVF9RU1MpCiAgICAgICAgcmV0dXJuIGJveAoKICAgIGRlZiBfYWRkX3JvdyhzZWxmKToKICAgICAgICBp
ZiBub3Qgc2VsZi5wcm9kdWN0czoKICAgICAgICAgICAgUU1lc3NhZ2VCb3guaW5mb3JtYXRpb24oc2VsZiwgIk5vIGl0ZW1zIiwg
IkFkZCBpdGVtcyBpbiBJbnZlbnRvcnkgZmlyc3QuIikKICAgICAgICAgICAgcmV0dXJuIE5vbmUKICAgICAgICByID0gc2VsZi50
Ymwucm93Q291bnQoKQogICAgICAgIHNlbGYudGJsLmluc2VydFJvdyhyKQoKICAgICAgICBjbWIgPSBSZXBvcnRQYWdlLnNlYXJj
aGFibGVfY29tYm8oCiAgICAgICAgICAgICItLSBTZWxlY3QgLS0iLCBbKGYie3BbJ25hbWUnXX0gICh7cFsnY29kZSddfSkiLCBw
WyJpZCJdKSBmb3IgcCBpbiBzZWxmLnByb2R1Y3RzXSkKICAgICAgICBjbWIuc2V0U3R5bGVTaGVldChJTlBVVF9RU1MpCiAgICAg
ICAgcXR5ID0gc2VsZi5fbnVtKFFTcGluQm94KCkpCiAgICAgICAgcXR5LnNldFJhbmdlKDEsIDEwXzAwMF8wMDApCiAgICAgICAg
cmF0ZSA9IHNlbGYuX251bShRRG91YmxlU3BpbkJveCgpKQogICAgICAgIHJhdGUuc2V0UmFuZ2UoMCwgMV8wMDBfMDAwXzAwMCkK
ICAgICAgICByYXRlLnNldERlY2ltYWxzKDIpCiAgICAgICAgZGlzYyA9IHNlbGYuX251bShRRG91YmxlU3BpbkJveCgpKQogICAg
ICAgIGRpc2Muc2V0UmFuZ2UoMCwgMTAwKQogICAgICAgIGRpc2Muc2V0RGVjaW1hbHMoMikKICAgICAgICB0YXggPSBzZWxmLl9u
dW0oUURvdWJsZVNwaW5Cb3goKSkKICAgICAgICB0YXguc2V0UmFuZ2UoMCwgMTAwKQogICAgICAgIHRheC5zZXREZWNpbWFscygy
KQogICAgICAgIGFtdCA9IFFMaW5lRWRpdCgiMC4wMCIpCiAgICAgICAgYW10LnNldFJlYWRPbmx5KFRydWUpCiAgICAgICAgYW10
LnNldFN0eWxlU2hlZXQoSU5QVVRfUVNTKQogICAgICAgIHJtID0gUVB1c2hCdXR0b24oIlx1MjcxNSIpCiAgICAgICAgcm0uc2V0
Q3Vyc29yKFF0LkN1cnNvclNoYXBlLlBvaW50aW5nSGFuZEN1cnNvcikKICAgICAgICBybS5zZXRGaXhlZFNpemUoNjQsIDM4KQog
ICAgICAgIHJtLnNldFRvb2xUaXAoIlJlbW92ZSB0aGlzIHJvdyIpCiAgICAgICAgcm0uc2V0U3R5bGVTaGVldCgKICAgICAgICAg
ICAgZiJRUHVzaEJ1dHRvbiB7eyBiYWNrZ3JvdW5kOiB7T1JBTkdFfTsgY29sb3I6ICNGRkZGRkY7IGJvcmRlcjogbm9uZTsgYm9y
ZGVyLXJhZGl1czogM3B4OyIKICAgICAgICAgICAgIiBmb250LXNpemU6IDE1cHg7IGZvbnQtd2VpZ2h0OiA3MDA7IH0gUVB1c2hC
dXR0b246aG92ZXIgeyBiYWNrZ3JvdW5kOiAjRDg1QTJFOyB9IikKCiAgICAgICAgZCA9IHsiY21iIjogY21iLCAicXR5IjogcXR5
LCAicmF0ZSI6IHJhdGUsICJkaXNjIjogZGlzYywgInRheCI6IHRheCwgImFtdCI6IGFtdH0KICAgICAgICBzZWxmLl9yb3dzLmFw
cGVuZChkKQogICAgICAgIGZvciBjb2wsIHcgaW4gKChzZWxmLkNfSVRFTSwgY21iKSwgKHNlbGYuQ19RVFksIHF0eSksIChzZWxm
LkNfUkFURSwgcmF0ZSksCiAgICAgICAgICAgICAgICAgICAgICAgKHNlbGYuQ19ESVNDLCBkaXNjKSwgKHNlbGYuQ19UQVgsIHRh
eCksIChzZWxmLkNfQU1ULCBhbXQpLAogICAgICAgICAgICAgICAgICAgICAgIChzZWxmLkNfREVMLCBybSkpOgogICAgICAgICAg
ICBzZWxmLnRibC5zZXRDZWxsV2lkZ2V0KHIsIGNvbCwgc2VsZi5fY2VsbCh3KSkKCiAgICAgICAgY21iLmN1cnJlbnRJbmRleENo
YW5nZWQuY29ubmVjdChsYW1iZGEgX2ksIHJvdz1kOiBzZWxmLl9vbl9wcm9kdWN0KHJvdykpCiAgICAgICAgY21iLmFjdGl2YXRl
ZC5jb25uZWN0KGxhbWJkYSBfaSwgcm93PWQ6IHNlbGYuX29uX3Byb2R1Y3Qocm93KSkKICAgICAgICBmb3IgdyBpbiAocXR5LCBy
YXRlLCBkaXNjLCB0YXgpOgogICAgICAgICAgICB3LnZhbHVlQ2hhbmdlZC5jb25uZWN0KHNlbGYuX3JlY2FsYykKICAgICAgICBy
bS5jbGlja2VkLmNvbm5lY3QobGFtYmRhIF89RmFsc2UsIHJvdz1kOiBzZWxmLl9yZW1vdmVfcm93KHJvdykpCiAgICAgICAgc2Vs
Zi5fcmVjYWxjKCkKICAgICAgICByZXR1cm4gZAoKICAgIGRlZiBfcmVtb3ZlX3JvdyhzZWxmLCBkKToKICAgICAgICBpZiBkIG5v
dCBpbiBzZWxmLl9yb3dzOgogICAgICAgICAgICByZXR1cm4KICAgICAgICBpID0gc2VsZi5fcm93cy5pbmRleChkKQogICAgICAg
IHNlbGYudGJsLnJlbW92ZVJvdyhpKQogICAgICAgIHNlbGYuX3Jvd3MucG9wKGkpCiAgICAgICAgaWYgbm90IHNlbGYuX3Jvd3Mg
YW5kIHNlbGYucHJvZHVjdHM6CiAgICAgICAgICAgIHNlbGYuX2FkZF9yb3coKQogICAgICAgIHNlbGYuX3JlY2FsYygpCgogICAg
ZGVmIF9wcm9kdWN0KHNlbGYsIHBpZCk6CiAgICAgICAgcmV0dXJuIG5leHQoKHAgZm9yIHAgaW4gc2VsZi5wcm9kdWN0cyBpZiBw
WyJpZCJdID09IHBpZCksIE5vbmUpCgogICAgZGVmIF9vbl9wcm9kdWN0KHNlbGYsIGQpOgogICAgICAgIHByb2QgPSBzZWxmLl9w
cm9kdWN0KFJlcG9ydFBhZ2UucGlja2VkX2RhdGEoZFsiY21iIl0pKQogICAgICAgIGlmIHByb2Q6CiAgICAgICAgICAgIGRbInJh
dGUiXS5zZXRWYWx1ZShmbG9hdChwcm9kWyJwcmljZSJdKSkKICAgICAgICBzZWxmLl9yZWNhbGMoKQoKICAgIGRlZiBfc2Nhbihz
ZWxmKToKICAgICAgICBjb2RlID0gc2VsZi50eHRfc2Nhbi50ZXh0KCkuc3RyaXAoKQogICAgICAgIGlmIG5vdCBjb2RlOgogICAg
ICAgICAgICByZXR1cm4KICAgICAgICBzZWxmLnR4dF9zY2FuLmNsZWFyKCkKICAgICAgICBwcm9kID0gbmV4dCgocCBmb3IgcCBp
biBzZWxmLnByb2R1Y3RzCiAgICAgICAgICAgICAgICAgICAgIGlmIHN0cihwWyJjb2RlIl0pLnN0cmlwKCkubG93ZXIoKSA9PSBj
b2RlLmxvd2VyKCkpLCBOb25lKQogICAgICAgIGlmIG5vdCBwcm9kOgogICAgICAgICAgICBRTWVzc2FnZUJveC5pbmZvcm1hdGlv
bihzZWxmLCAiSXRlbSBub3QgZm91bmQiLCBmIk5vIGl0ZW0gZm91bmQgZm9yICd7Y29kZX0nLiIpCiAgICAgICAgICAgIHJldHVy
bgogICAgICAgIGZvciBkIGluIHNlbGYuX3Jvd3M6ICAgICAgICAgICAgICAgICAgICAgICAjIHNhbWUgaXRlbSBhZ2FpbiAtPiBx
dHkgKyAxCiAgICAgICAgICAgIGlmIFJlcG9ydFBhZ2UucGlja2VkX2RhdGEoZFsiY21iIl0pID09IHByb2RbImlkIl06CiAgICAg
ICAgICAgICAgICBkWyJxdHkiXS5zZXRWYWx1ZShkWyJxdHkiXS52YWx1ZSgpICsgMSkKICAgICAgICAgICAgICAgIHJldHVybgog
ICAgICAgIHRhcmdldCA9IG5leHQoKGQgZm9yIGQgaW4gc2VsZi5fcm93cyBpZiBkWyJjbWIiXS5jdXJyZW50SW5kZXgoKSA8PSAw
KSwgTm9uZSkgXAogICAgICAgICAgICBvciBzZWxmLl9hZGRfcm93KCkKICAgICAgICBpZiB0YXJnZXQgaXMgbm90IE5vbmU6CiAg
ICAgICAgICAgIHRhcmdldFsiY21iIl0uc2V0Q3VycmVudEluZGV4KHRhcmdldFsiY21iIl0uZmluZERhdGEocHJvZFsiaWQiXSkp
CiAgICAgICAgICAgIHNlbGYuX29uX3Byb2R1Y3QodGFyZ2V0KQoKICAgICMgPT09PT09PT09PT09PT09PT09PT09PT09PT09PT09
PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PSBtYXRocwogICAgZGVmIF9saW5lKHNlbGYsIGQpOgogICAgICAgIHF0
eSA9IGRbInF0eSJdLnZhbHVlKCkKICAgICAgICByYXRlID0gX2QoZFsicmF0ZSJdLnZhbHVlKCkpCiAgICAgICAgZ3Jvc3MgPSBf
ZChEZWNpbWFsKHF0eSkgKiByYXRlKQogICAgICAgIGRpc2MgPSBfZChncm9zcyAqIERlY2ltYWwoc3RyKGRbImRpc2MiXS52YWx1
ZSgpKSkgLyAxMDApCiAgICAgICAgdGF4ID0gX2QoKGdyb3NzIC0gZGlzYykgKiBEZWNpbWFsKHN0cihkWyJ0YXgiXS52YWx1ZSgp
KSkgLyAxMDApCiAgICAgICAgcmV0dXJuIGdyb3NzLCBkaXNjLCB0YXgKCiAgICBkZWYgX3JlY2FsYyhzZWxmLCAqXyk6CiAgICAg
ICAgc3ViID0gRGVjaW1hbCgiMCIpCiAgICAgICAgbG93ID0gW10KICAgICAgICBmb3IgZCBpbiBzZWxmLl9yb3dzOgogICAgICAg
ICAgICBncm9zcywgZGlzYywgdGF4ID0gc2VsZi5fbGluZShkKQogICAgICAgICAgICBhbW91bnQgPSBncm9zcyAtIGRpc2MgKyB0
YXgKICAgICAgICAgICAgZFsiYW10Il0uc2V0VGV4dChfbW9uZXkoYW1vdW50KSkKICAgICAgICAgICAgcGlkID0gUmVwb3J0UGFn
ZS5waWNrZWRfZGF0YShkWyJjbWIiXSkKICAgICAgICAgICAgaWYgcGlkIGlzIG5vdCBOb25lOgogICAgICAgICAgICAgICAgc3Vi
ICs9IGFtb3VudAogICAgICAgICAgICAgICAgcHJvZCA9IHNlbGYuX3Byb2R1Y3QocGlkKQogICAgICAgICAgICAgICAgaWYgcHJv
ZCBhbmQgZFsicXR5Il0udmFsdWUoKSA+IHByb2RbInN0b2NrIl06CiAgICAgICAgICAgICAgICAgICAgbG93LmFwcGVuZChwcm9k
WyJuYW1lIl0pCiAgICAgICAgZ3JhbmRfZGlzYyA9IF9kKHNlbGYuc3BuX2dyYW5kX2Rpc2MudmFsdWUoKSkKICAgICAgICBncmFu
ZCA9IHN1YiAtIGdyYW5kX2Rpc2MKICAgICAgICBzZWxmLm91dF9zdWIuc2V0VGV4dChfbW9uZXkoc3ViKSkKICAgICAgICBzZWxm
Lm91dF9ncmFuZC5zZXRUZXh0KF9tb25leShncmFuZCkpCiAgICAgICAgcHJldiA9IHNlbGYuX2JhbGFuY2UgaWYgc2VsZi5fYmFs
YW5jZSBpcyBub3QgTm9uZSBlbHNlIERlY2ltYWwoIjAiKQogICAgICAgIHNlbGYub3V0X3ByZXYuc2V0VGV4dChfbW9uZXkocHJl
dikgaWYgc2VsZi5fYmFsYW5jZSBpcyBub3QgTm9uZSBlbHNlICJuL2EiKQogICAgICAgIHNlbGYub3V0X25ldC5zZXRUZXh0KF9t
b25leShncmFuZCArIHByZXYpKQogICAgICAgIHNlbGYubGJsX3dhcm4uc2V0VGV4dCgKICAgICAgICAgICAgIlN0b2NrIGlzIGxv
d2VyIHRoYW4gdGhlIHF1YW50aXR5IGZvcjogIiArICIsICIuam9pbihsb3cpCiAgICAgICAgICAgICsgIi4gRGlzcGF0Y2ggd2ls
bCBiZSBibG9ja2VkIHVudGlsIHN0b2NrIGlzIGF2YWlsYWJsZS4iIGlmIGxvdyBlbHNlICIiKQoKICAgIGRlZiBfY29sbGVjdChz
ZWxmKSAtPiBMaXN0W0RpY3Rbc3RyLCBBbnldXToKICAgICAgICBvdXQgPSBbXQogICAgICAgIGZvciBkIGluIHNlbGYuX3Jvd3M6
CiAgICAgICAgICAgIHBpZCA9IFJlcG9ydFBhZ2UucGlja2VkX2RhdGEoZFsiY21iIl0pCiAgICAgICAgICAgIGlmIHBpZCBpcyBO
b25lOgogICAgICAgICAgICAgICAgY29udGludWUKICAgICAgICAgICAgb3V0LmFwcGVuZCh7CiAgICAgICAgICAgICAgICAicHJv
ZHVjdF9pZCI6IHBpZCwKICAgICAgICAgICAgICAgICJxdWFudGl0eSI6IGRbInF0eSJdLnZhbHVlKCksCiAgICAgICAgICAgICAg
ICAidW5pdF9wcmljZSI6IF9kKGRbInJhdGUiXS52YWx1ZSgpKSwKICAgICAgICAgICAgICAgICJkaXNjb3VudF9wZXJjZW50Ijog
RGVjaW1hbChzdHIoZFsiZGlzYyJdLnZhbHVlKCkpKSwKICAgICAgICAgICAgICAgICJ0YXhfcGVyY2VudCI6IERlY2ltYWwoc3Ry
KGRbInRheCJdLnZhbHVlKCkpKSwKICAgICAgICAgICAgfSkKICAgICAgICByZXR1cm4gb3V0CgogICAgIyA9PT09PT09PT09PT09
PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PSBzYXZlCiAgICBkZWYgX3NhdmUoc2Vs
Zik6CiAgICAgICAgaWYgbm90IHNlbGYuYnRuX3NhdmUuaXNFbmFibGVkKCk6CiAgICAgICAgICAgIHJldHVybgogICAgICAgIGNp
ZCA9IFJlcG9ydFBhZ2UucGlja2VkX2RhdGEoc2VsZi5jbWJfY3VzdG9tZXIpCiAgICAgICAgaWYgY2lkIGlzIE5vbmU6CiAgICAg
ICAgICAgIFFNZXNzYWdlQm94Lndhcm5pbmcoc2VsZiwgIkN1c3RvbWVyIHJlcXVpcmVkIiwgIlBsZWFzZSBzZWxlY3QgYSBjdXN0
b21lci4iKQogICAgICAgICAgICByZXR1cm4KICAgICAgICBpdGVtcyA9IHNlbGYuX2NvbGxlY3QoKQogICAgICAgIGlmIG5vdCBp
dGVtczoKICAgICAgICAgICAgUU1lc3NhZ2VCb3gud2FybmluZyhzZWxmLCAiTm8gaXRlbXMiLCAiU2VsZWN0IGF0IGxlYXN0IG9u
ZSBpdGVtLiIpCiAgICAgICAgICAgIHJldHVybgogICAgICAgIGlmIGFueShpWyJ1bml0X3ByaWNlIl0gPD0gMCBmb3IgaSBpbiBp
dGVtcyk6CiAgICAgICAgICAgIFFNZXNzYWdlQm94Lndhcm5pbmcoc2VsZiwgIlJhdGUgcmVxdWlyZWQiLCAiRXZlcnkgaXRlbSBu
ZWVkcyBhIHJhdGUgZ3JlYXRlciB0aGFuIDAuIikKICAgICAgICAgICAgcmV0dXJuCiAgICAgICAgaWRzID0gW2lbInByb2R1Y3Rf
aWQiXSBmb3IgaSBpbiBpdGVtc10KICAgICAgICBpZiBsZW4oaWRzKSAhPSBsZW4oc2V0KGlkcykpOgogICAgICAgICAgICBRTWVz
c2FnZUJveC53YXJuaW5nKHNlbGYsICJEdXBsaWNhdGUgaXRlbSIsCiAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIkFu
IGl0ZW0gaXMgYWRkZWQgdHdpY2UuIFBsZWFzZSBtZXJnZSBpdHMgcXVhbnRpdGllcyBpbnRvIG9uZSByb3cuIikKICAgICAgICAg
ICAgcmV0dXJuCiAgICAgICAgZHVlID0gTm9uZQogICAgICAgIGlmIHNlbGYuZHRfZHVlLmRhdGUoKSAhPSBzZWxmLmR0X2R1ZS5t
aW5pbXVtRGF0ZSgpOgogICAgICAgICAgICBkdWUgPSBzZWxmLmR0X2R1ZS5kYXRlKCkudG9QeXRob24oKQogICAgICAgIHNlbGYu
YnRuX3NhdmUuc2V0RW5hYmxlZChGYWxzZSkKICAgICAgICB0cnk6CiAgICAgICAgICAgIG9pZCA9IFNhbGVzU2VydmljZS5jcmVh
dGVfb3JkZXIoCiAgICAgICAgICAgICAgICBjdXN0b21lcl9pZD1jaWQsCiAgICAgICAgICAgICAgICBpdGVtcz1pdGVtcywKICAg
ICAgICAgICAgICAgIG9yZGVyX2RhdGU9c2VsZi5kdF9kYXRlLmRhdGUoKS50b1B5dGhvbigpLAogICAgICAgICAgICAgICAgZXhw
ZWN0ZWRfZGlzcGF0Y2hfZGF0ZT1kdWUsCiAgICAgICAgICAgICAgICB0YXhfcGVyY2VudD1EZWNpbWFsKCIwIiksCiAgICAgICAg
ICAgICAgICBub3Rlcz1zZWxmLnR4dF9kZXNjLnRleHQoKSwKICAgICAgICAgICAgICAgIGdyYW5kX2Rpc2NvdW50PV9kKHNlbGYu
c3BuX2dyYW5kX2Rpc2MudmFsdWUoKSksCiAgICAgICAgICAgICkKICAgICAgICBleGNlcHQgKFZhbHVlRXJyb3IsIFBlcm1pc3Np
b25FcnJvcikgYXMgZXhjOgogICAgICAgICAgICBRTWVzc2FnZUJveC53YXJuaW5nKHNlbGYsICJDYW5ub3Qgc2F2ZSBpbnZvaWNl
Iiwgc3RyKGV4YykpCiAgICAgICAgICAgIHJldHVybgogICAgICAgIGV4Y2VwdCBFeGNlcHRpb24gYXMgZXhjOgogICAgICAgICAg
ICBRTWVzc2FnZUJveC5jcml0aWNhbChzZWxmLCAiRXJyb3IiLCBmIlVuZXhwZWN0ZWQgZXJyb3Igd2hpbGUgc2F2aW5nOlxue2V4
Y30iKQogICAgICAgICAgICByZXR1cm4KICAgICAgICBmaW5hbGx5OgogICAgICAgICAgICBzZWxmLmJ0bl9zYXZlLnNldEVuYWJs
ZWQoVHJ1ZSkKICAgICAgICBzZWxmLnNhdmVkLmVtaXQob2lkKQoKICAgIGRlZiBfY2FuY2VsKHNlbGYpOgogICAgICAgIGlmIHNl
bGYuaXNfZGlydHkoKToKICAgICAgICAgICAgYXNrID0gUU1lc3NhZ2VCb3gucXVlc3Rpb24oCiAgICAgICAgICAgICAgICBzZWxm
LCAiRGlzY2FyZCBpbnZvaWNlIiwKICAgICAgICAgICAgICAgICJEaXNjYXJkIHRoaXMgaW52b2ljZT8gTm90aGluZyBoYXMgYmVl
biBzYXZlZCB5ZXQuIiwKICAgICAgICAgICAgICAgIFFNZXNzYWdlQm94LlN0YW5kYXJkQnV0dG9uLlllcyB8IFFNZXNzYWdlQm94
LlN0YW5kYXJkQnV0dG9uLk5vLAogICAgICAgICAgICAgICAgUU1lc3NhZ2VCb3guU3RhbmRhcmRCdXR0b24uTm8pCiAgICAgICAg
ICAgIGlmIGFzayAhPSBRTWVzc2FnZUJveC5TdGFuZGFyZEJ1dHRvbi5ZZXM6CiAgICAgICAgICAgICAgICByZXR1cm4KICAgICAg
ICBzZWxmLmNhbmNlbGxlZC5lbWl0KCkK
"""

def fail(msg):
    print("ERROR:", msg)
    sys.exit(1)

if not os.path.isfile(VIEW):
    fail("ui/views/sale_invoice_view.py not found. Put this file in the folder that has main.py.")

s = open(VIEW, encoding="utf-8").read()
if "SaleInvoiceCreatePage" in s:
    print("sale_invoice_view.py is already patched.")
else:
    shutil.copy(VIEW, VIEW + ".bak_createpage")

    def rep(old, new):
        global s
        if old not in s:
            fail("Could not find this text in sale_invoice_view.py, send it to Claude:\n" + old[:120])
        s = s.replace(old, new, 1)

    rep("    QDateEdit, QHBoxLayout, QLabel, QMessageBox, QToolButton, QVBoxLayout,\n    QWidget,\n)",
        "    QDateEdit, QHBoxLayout, QLabel, QMessageBox, QStackedWidget, QToolButton,\n    QVBoxLayout, QWidget,\n)")
    rep("from ui.views.report_common import MUTED, ReportPage",
        "from ui.views.report_common import MUTED, ReportPage\nfrom ui.views.sale_invoice_create_page import SaleInvoiceCreatePage")
    rep("    def _build(self):\n        fcard = self.card()",
"""    def _build(self):
        self.stack = QStackedWidget()
        self.list_page = QWidget()
        self.list_page.setStyleSheet("background: transparent;")
        list_lay = QVBoxLayout(self.list_page)
        list_lay.setContentsMargins(0, 0, 0, 0)
        list_lay.setSpacing(14)
        self.create_page = SaleInvoiceCreatePage()
        self.create_page.saved.connect(self._on_created)
        self.create_page.cancelled.connect(self._show_list)
        self.stack.addWidget(self.list_page)
        self.stack.addWidget(self.create_page)
        self.body.addWidget(self.stack, 1)

        fcard = self.card()""")
    rep("        self.body.addWidget(fcard)\n", "        list_lay.addWidget(fcard)\n")
    rep("        self.body.addWidget(tcard, 1)\n", "        list_lay.addWidget(tcard, 1)\n")

    a = s.find("    def _create(self):")
    b = s.find("    def _print(self):")
    if a < 0 or b < 0 or b < a:
        fail("Could not find _create/_print in sale_invoice_view.py")
    NEW = """    def _create(self):
        \"\"\"Open the Create Invoice screen (inside this page).\"\"\"
        if not SalesService.can("create"):
            QMessageBox.warning(self, "Create Invoice", "Your role cannot create sales.")
            return
        try:
            self.create_page.start_new()
        except Exception as exc:
            QMessageBox.critical(self, "Create Invoice", f"Unable to open the screen.\\n\\n{exc}")
            return
        self.stack.setCurrentWidget(self.create_page)

    def _show_list(self):
        self.stack.setCurrentWidget(self.list_page)

    def _on_created(self, oid: int):
        \"\"\"Order saved -> verify -> approve -> confirm (as far as the role allows).\"\"\"
        self._show_list()
        stage, stopped = "Draft", ""
        try:
            for action, label, run in (
                ("verify", "Verified", SalesService.verify_order),
                ("approve", "Approved", SalesService.approve_order),
            ):
                if not SalesService.can(action):
                    stopped = ("Owner approval is needed next." if action == "approve"
                               else "Verification is needed next.")
                    break
                run(oid)
                stage = label
            res = None
            if not stopped:
                if SalesService.can("confirm"):
                    res = SalesService.confirm_order(oid)
                else:
                    stopped = "Confirming the sale is needed next."
        except Exception as exc:
            self.refresh_data()
            QMessageBox.warning(
                self, "Create Invoice",
                f"The order was saved (status: {stage}) but the invoice was not created.\\n\\n{exc}\\n\\n"
                "You can continue from the Sale Order screen.")
            return

        self.refresh_data()
        if res:
            ask = QMessageBox.question(
                self, "Invoice created",
                f"Sales Invoice {res['invoice_number']} was created.\\n\\nOpen the invoice slip now?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if ask == QMessageBox.StandardButton.Yes:
                SalesSlipDialog(oid, start_with=DOC_INVOICE, parent=self).exec()
        else:
            QMessageBox.information(
                self, "Order saved",
                f"The order was saved (status: {stage}).\\n{stopped}\\n\\n"
                "Continue it from the Sale Order screen.")

"""
    s = s[:a] + NEW + s[b:]
    open(VIEW, "w", encoding="utf-8").write(s)
    print("Patched sale_invoice_view.py (backup: sale_invoice_view.py.bak_createpage)")


# ---------------------------------------------------------------- backend
SVC = os.path.join(ROOT, "services", "sales_service.py")
if not os.path.isfile(SVC):
    fail("services/sales_service.py not found.")
t = open(SVC, encoding="utf-8").read()
if "grand_discount" in t:
    print("sales_service.py is already patched.")
else:
    shutil.copy(SVC, SVC + ".bak_createpage")

    def srep(old, new):
        global t
        if t.count(old) != 1:
            fail("sales_service.py: expected text not found exactly once, send it to Claude:\n" + old[:140])
        t = t.replace(old, new, 1)

    srep('        tax_percent: Decimal = Decimal("0"),\n        notes: str = "",\n    ) -> int:\n        _require_role("create")',
         '        tax_percent: Decimal = Decimal("0"),\n        notes: str = "",\n        grand_discount: Decimal = Decimal("0"),\n    ) -> int:\n        _require_role("create")')
    srep('            gross_total = Decimal("0")\n            disc_total = Decimal("0")\n            lines = []',
         '            gross_total = Decimal("0")\n            disc_total = Decimal("0")\n            tax_lines = Decimal("0")\n            lines = []')
    srep('                pct = Decimal(str(it.get("discount_percent") or 0))\n',
         '                pct = Decimal(str(it.get("discount_percent") or 0))\n                tpct = Decimal(str(it.get("tax_percent") or 0))\n')
    srep('                    raise ValueError(f"Line {n}: discount % must be between 0 and 100.")\n',
         '                    raise ValueError(f"Line {n}: discount % must be between 0 and 100.")\n                if tpct < 0 or tpct > 100:\n                    raise ValueError(f"Line {n}: tax % must be between 0 and 100.")\n')
    srep('                disc = _q(gross * pct / 100)\n',
         '                disc = _q(gross * pct / 100)\n                ltax = _q((gross - disc) * tpct / 100)\n                tax_lines += ltax\n')
    srep('                    tax_amount=Decimal("0.00"),\n                    line_total=gross - disc,\n                    dispatched_quantity=0,',
         '                    tax_amount=ltax,\n                    line_total=gross - disc,\n                    dispatched_quantity=0,')
    srep('            tax = _q(taxable * tax_percent / 100)\n            total = taxable + tax\n',
         '            tax = _q(taxable * tax_percent / 100) + tax_lines\n            grand_disc = _q(grand_discount)\n            if grand_disc < 0:\n                raise ValueError("Grand discount cannot be negative.")\n            if grand_disc > taxable + tax:\n                raise ValueError("Grand discount cannot be more than the invoice total.")\n            total = taxable + tax - grand_disc\n')
    srep('                subtotal=gross_total,\n                discount_amount=disc_total,\n                tax_amount=tax,',
         '                subtotal=gross_total,\n                discount_amount=disc_total + grand_disc,\n                tax_amount=tax,')
    open(SVC, "w", encoding="utf-8").write(t)
    print("Patched services/sales_service.py (backup: sales_service.py.bak_createpage)")

open(PAGE, "wb").write(base64.b64decode("".join(PAGE_B64.split())))
print("Wrote ui/views/sale_invoice_create_page.py")

import py_compile
for f in (VIEW, PAGE, SVC):
    py_compile.compile(f, doraise=True)
print("Syntax OK. Now close the app completely and start it again.")
