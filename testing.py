import opendataloader_pdf

# Batch all files in one call — each convert() spawns a JVM process, so repeated calls are slow
opendataloader_pdf.convert(
    input_path=["C:\\Side-Projects\\opendataloader\\1__Harman.pdf"],
    output_dir="output/",
    format="markdown,json"
)