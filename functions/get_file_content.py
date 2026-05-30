import os
def get_file_content(working_directory: str, file_path: str) -> str:
    file_content_string = None
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        
       

        valid_target_dir = target_file.startswith(working_dir_abs)
        if not valid_target_dir:
            return f'Error: Cannot list "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return f'Error: File not found or is not a regular file: "{target_file}"'
        
        with open(target_file, "r") as f:
            file_content_string = f.read(10000)
            if f.read(1):
                file_content_string += f'[...File "{target_file}" truncated at 10000 characters]'
    
    except Exception as e: 
        return f"Error: {e}"
    return file_content_string
    
    
    
    