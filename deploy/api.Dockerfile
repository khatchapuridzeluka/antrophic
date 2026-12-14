FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /repo
COPY Directory.Build.props stylecop.json .editorconfig ./
COPY src/GradeMate.Domain/GradeMate.Domain.csproj src/GradeMate.Domain/
COPY src/GradeMate.Application/GradeMate.Application.csproj src/GradeMate.Application/
COPY src/GradeMate.Infrastructure/GradeMate.Infrastructure.csproj src/GradeMate.Infrastructure/
COPY src/GradeMate.WebAPI/GradeMate.WebAPI.csproj src/GradeMate.WebAPI/
RUN dotnet restore src/GradeMate.WebAPI/GradeMate.WebAPI.csproj
COPY src/ src/
COPY data/grademate/corpus/ data/grademate/corpus/
RUN dotnet publish src/GradeMate.WebAPI/GradeMate.WebAPI.csproj -c Release --no-restore -o /app

FROM mcr.microsoft.com/dotnet/aspnet:10.0
COPY --from=docker:29-cli /usr/local/bin/docker /usr/local/bin/docker
RUN mkdir -p /data && chown $APP_UID /data
WORKDIR /app
COPY --from=build /app ./
USER $APP_UID
EXPOSE 8080
ENTRYPOINT ["dotnet", "GradeMate.WebAPI.dll"]
