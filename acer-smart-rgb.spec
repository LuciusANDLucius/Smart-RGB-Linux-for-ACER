Name:           acer-smart-rgb
Version:        1.1.0
Release:        1%{?dist}
Summary:        Smart RGB Keyboard and Turbo fan for Acer Predator/Nitro

License:        GPL
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch
Requires:       python3, dkms, make, gcc, python3-pyqt6, polkit

%description
Smart RGB Keyboard module for Acer laptops. Uses DKMS for kernel module.

%prep
%setup -q -n %{name}-%{version}

%build

%install
rm -rf $RPM_BUILD_ROOT
mkdir -p $RPM_BUILD_ROOT/usr/src/facer-%{version}/src
cp -a src/* $RPM_BUILD_ROOT/usr/src/facer-%{version}/src/
cp Makefile $RPM_BUILD_ROOT/usr/src/facer-%{version}/
cp dkms.conf $RPM_BUILD_ROOT/usr/src/facer-%{version}/

mkdir -p $RPM_BUILD_ROOT/usr/bin
install -m 755 smart_rgb.py $RPM_BUILD_ROOT/usr/bin/smart-rgb
install -m 755 smart_rgb_ui.py $RPM_BUILD_ROOT/usr/bin/smart-rgb-ui

mkdir -p $RPM_BUILD_ROOT/etc/smart-rgb
install -m 644 config.json $RPM_BUILD_ROOT/etc/smart-rgb/config.json

mkdir -p $RPM_BUILD_ROOT/usr/share/applications
install -m 644 smart-rgb-ui.desktop $RPM_BUILD_ROOT/usr/share/applications/

mkdir -p $RPM_BUILD_ROOT/usr/lib/systemd/system
install -m 644 smart-rgb.service $RPM_BUILD_ROOT/usr/lib/systemd/system/

%post
dkms add -m facer -v %{version} >/dev/null 2>&1 || true
dkms build -m facer -v %{version} >/dev/null 2>&1 || true
dkms install -m facer -v %{version} >/dev/null 2>&1 || true
systemctl daemon-reload
systemctl enable smart-rgb.service >/dev/null 2>&1 || true

%preun
if [ $1 -eq 0 ]; then
    systemctl stop smart-rgb.service >/dev/null 2>&1 || true
    systemctl disable smart-rgb.service >/dev/null 2>&1 || true
    dkms remove -m facer -v %{version} --all >/dev/null 2>&1 || true
fi

%files
/usr/src/facer-%{version}
/usr/bin/smart-rgb
/usr/bin/smart-rgb-ui
/usr/share/applications/smart-rgb-ui.desktop
%config(noreplace) /etc/smart-rgb/config.json
/usr/lib/systemd/system/smart-rgb.service

%changelog
* Mon Jul 21 2026 Lucius - 1.1.0-1
- Thêm giao diện Desktop (smart-rgb-ui) bằng PyQt6
- Thêm file .desktop để tích hợp vào Application Menu
- Thêm python3-pyqt6, polkit vào danh sách dependencies
* Tue Jul 20 2026 Lucius - 1.0.0-1
- Initial release
