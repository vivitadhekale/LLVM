from clang import cindex


class BaseParser:

    _libclang_initialized = False

    def __init__(self, libclang_path):

        # If libclang already loaded, do NOT try to set again
        if not BaseParser._libclang_initialized:

            if not cindex.Config.loaded:
                cindex.Config.set_library_file(libclang_path)

            BaseParser._libclang_initialized = True

        self.index = cindex.Index.create()

    def parse(self, file_path):
        return self.index.parse(file_path)