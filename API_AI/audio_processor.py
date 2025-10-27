import os
import logging
import wave

logger = logging.getLogger(__name__)

class AudioProcessor:
    def __init__(self):
        # Para streaming em tempo real, não precisamos salvar arquivos
        # Apenas processamos chunks em memória
        pass

    def save_streaming_audio(self, audio_data, filename):
        """
        DEPRECATED: Para streaming em tempo real, não salvamos arquivos.
        Mantido apenas para compatibilidade com código legado.
        """
        logger.warning("save_streaming_audio é deprecated - streaming em tempo real não salva arquivos")
        return f"memory://{filename}"  # Retorna um identificador virtual

    def save_streaming_audio_with_metadata(self, audio_data, filename, sample_rate=44100, channels=1, bit_depth=16):
        """
        DEPRECATED: Para streaming em tempo real, não salvamos arquivos.
        Mantido apenas para compatibilidade com código legado.
        """
        logger.warning("save_streaming_audio_with_metadata é deprecated - streaming em tempo real não salva arquivos")
        return f"memory://{filename}"  # Retorna um identificador virtual
            raise