Name:		ecj
Epoch:		2
Version:	3.46.100
Release:	2
Summary:	Eclipse Compiler for Java
Group:		Development/Java
License:	EPL-2.0
URL:		https://github.com/eclipse-jdt/eclipse.jdt.core
# Platform drop R4_41. The batch compiler's Bundle-Version is 3.46.100.
Source0:	https://github.com/eclipse-jdt/eclipse.jdt.core/archive/refs/tags/R4_41.tar.gz#/eclipse.jdt.core-R4_41.tar.gz
Source1:	ecj.1

BuildArch:	noarch
BuildRequires:	java-current-devel
BuildRequires:	ant
BuildRequires:	sysjar

%description
The Eclipse JDT batch compiler. Tomcat's Jasper engine uses it to compile
JSP pages. This is built from the R4_41 sources against the system JDK.
The prebuilt javax23api stub jar shipped in the upstream module is not used.

%prep
%setup -q -n eclipse.jdt.core-R4_41
sed -i 's/3\.46\.100\.qualifier/3.46.100/' org.eclipse.jdt.core.compiler.batch/META-INF/MANIFEST.MF

%build
export JAVA_HOME="${JAVA_HOME:-/usr/lib/jvm/java}"
cd org.eclipse.jdt.core.compiler.batch
find src -name '*.java' > sources.list
mkdir -p classes/META-INF/services
"$JAVA_HOME/bin/javac" -encoding UTF-8 -proc:none -Xlint:-dep-ann \
	-cp /usr/share/java/ant.jar \
	-d classes @sources.list
(cd src && find . -type f ! -name '*.java' -print0 | cpio -0pdmu ../classes)
cp META-INF/services/javax.tools.JavaCompiler classes/META-INF/services/
cp META-INF/eclipse.inf classes/META-INF/
"$JAVA_HOME/bin/jar" --create --manifest META-INF/MANIFEST.MF --file ecj.jar -C classes .
cat > ecj.pom << EOF
<?xml version="1.0" encoding="UTF-8"?>
<project>
  <modelVersion>4.0.0</modelVersion>
  <groupId>org.eclipse.jdt</groupId>
  <artifactId>ecj</artifactId>
  <version>%{version}</version>
  <name>Eclipse Compiler for Java</name>
  <description>Batch compiler from the Eclipse JDT R4_41 sources.</description>
  <licenses>
    <license><name>EPL-2.0</name></license>
  </licenses>
</project>
EOF

%install
sysjar install --buildroot %{buildroot} \
	--artifact org.eclipse.jdt.core.compiler.batch/ecj.pom:org.eclipse.jdt.core.compiler.batch/ecj.jar \
	--file-name ecj --link %{name} \
	--filelist .mfiles
install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/ecj << EOF
#!/bin/sh
exec java -jar %{_javadir}/ecj.jar "\$@"
EOF
chmod 755 %{buildroot}%{_bindir}/ecj
install -D -m 644 %{SOURCE1} %{buildroot}%{_mandir}/man1/ecj.1

%files -f .mfiles
%{_bindir}/ecj
%{_mandir}/man1/ecj.1*
%doc LICENSE NOTICE README.md
