namespace GradeMate.Application.Exceptions;

public class LanguageModelUnavailableException(string message, Exception? innerException = null)
    : Exception(message, innerException);
